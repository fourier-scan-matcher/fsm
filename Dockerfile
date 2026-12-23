# FSM (Filotheou et al., IROS 2022): replication of the experiments of the paper, CPU only.
#
#   docker build -t fsm:demo .
#   docker run --rm fsm:demo                                      # short run, about 15 min
#   docker run --rm -e STRIDE=8 -e REPS=3 -e PAIRS=300 fsm:demo   # long run, about 50 min
#
# Steps and results: docker/REPLICATION_LOG.md.
#
# Ubuntu 16.04 is used because it ships the versions of the paper's time: CGAL 4.7, PCL 1.7, GCC 5.4.
# The scans, the test program and the raw logs are downloaded at a fixed commit from the authors'
# repository https://github.com/fourier-scan-matcher/scan-matching-tests; they are not part of this one.

# ---- stage 1: partial download (the whole repository has about 6 GB) ----
FROM debian:bookworm-slim AS fetch
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
  && rm -rf /var/lib/apt/lists/*
ARG TESTS_COMMIT=e21951855fdb8d53d2664fc9459cc1b7128c0fd0
COPY docker/sparse.txt /sparse.txt
RUN git init -q /smt && cd /smt \
  && git remote add origin https://github.com/fourier-scan-matcher/scan-matching-tests.git \
  && git config remote.origin.promisor true \
  && git config remote.origin.partialclonefilter blob:none \
  && git config http.lowSpeedLimit 1000 && git config http.lowSpeedTime 60 \
  && git sparse-checkout init --no-cone && cp /sparse.txt .git/info/sparse-checkout \
  && for i in 1 2 3 4 5; do git fetch -q --depth 1 --filter=blob:none origin "$TESTS_COMMIT" && break; sleep 5; done \
  && for i in 1 2 3 4 5; do git checkout -q "$TESTS_COMMIT" && break; sleep 5; done \
  && test "$(git rev-parse HEAD)" = "$TESTS_COMMIT" \
  && test -f datasets/mit_killian/dataset_17479.txt && rm -rf .git

# ---- stage 2: build and run ----
FROM ros:kinetic-perception
# The old ROS snapshot server is closed: use packages.ros.org (only for ros-kinetic-csm).
RUN rm -f /etc/apt/sources.list.d/*.list && apt-get update \
  && apt-get install -y --no-install-recommends curl ca-certificates \
  && curl -fsSL --retry 5 https://raw.githubusercontent.com/ros/rosdistro/master/ros.key | apt-key add - \
  && echo "deb http://packages.ros.org/ros/ubuntu xenial main" > /etc/apt/sources.list.d/ros.list \
  && apt-get update && apt-get install -y --no-install-recommends \
     libcgal-dev libcgal-qt5-11 libfftw3-dev libeigen3-dev libgsl-dev ros-kinetic-csm python3-numpy \
  && rm -rf /var/lib/apt/lists/*
ENV PKG_CONFIG_PATH=/opt/ros/kinetic/lib/pkgconfig LD_LIBRARY_PATH=/opt/ros/kinetic/lib

COPY --from=fetch /smt /opt/scan-matching-tests
RUN mkdir -p /opt/scan-matching-tests/build && cd /opt/scan-matching-tests/build \
  && cmake .. && make -j2

COPY . /opt/fsm
# LOGS is the switch of the authors' code that writes the error of every sample to a file.
RUN mkdir -p /opt/fsm/build && cd /opt/fsm/build && cmake -DCMAKE_CXX_FLAGS=-DLOGS .. && make -j2
RUN mkdir -p /opt/fsm/build_pairs && cd /opt/fsm/build_pairs && cmake ../docker/demo && make -j2

RUN useradd -m fsm && mkdir -p /out && chown fsm /out
USER fsm
ENV OUT=/out STRIDE=25 REPS=1 PAIRS=20 JOBS=2
CMD ["bash", "/opt/fsm/docker/demo/run_demo.sh"]
