---
venue: IROS
year: 2022
repo: fourier-scan-matcher__fsm
url: https://github.com/fourier-scan-matcher/fsm
commit: 7566f67
paper: "FSM: Correspondenceless scan-matching of panoramic 2D range scans"
languages: C++, Python (comparison script)
ros: none
upstream_docker: none
replication_files: Dockerfile, docker/sparse.txt, docker/demo/run_demo.sh, docker/demo/compare.py, docker/demo/same_pairs.cpp, docker/demo/CMakeLists.txt, docker/demo/paper_fig4.csv
base_image: "ros:kinetic-perception (Ubuntu 16.04; used only for CGAL 4.7, PCL 1.7, csm)"
gpu_required: "no"
data: "778 scans bundled; five data sets of the paper (45402 scans), test program and raw logs downloaded from fourier-scan-matcher/scan-matching-tests at e219518 (partial download)"
demo: "A) the authors' test program on the five data sets of Fig. 4 (30 configurations); B) sm_node of this repository on the bundled scans against the authors' raw logs (30 configurations); C) fsm.h and the matcher of the test program on the same scan pairs"
run_command: "docker build -t osrr/fourier-scan-matcher__fsm:demo . && docker run --rm osrr/fourier-scan-matcher__fsm:demo"
result: success
result_detail: "Fig. 4, five data sets, 5676 pairs per configuration (paper 454020): 239/240 quartiles, medians and means of FSM agree within the sampling and reading error (medians 0.94-1.05 of the paper's); below 0.0625 deg 71-74 % and 33-36 % (paper 72-74 %, 33-36 %); authors' raw logs: 240/240 agree; fsm.h and the test program: 9014/9020 equal poses; second run 235/240, 240/240, 627/627"
fixes: "no change to the authors' code; expired ROS apt key (current key from ros/rosdistro); libcgal-qt5-11 needed by the CGAL 4.7 CMake files; error files need -DLOGS and existing folders; own driver for the same-pairs comparison"
image_size: 2.59 GB
build_minutes: 3
work_minutes: 100
date: "2026-12-23"
---

## Summary

FSM finds the motion between two 360 degree 2D range scans with the Fourier transform, without matching points. This log replicates the main experiment of the paper, Fig. 4: the errors of FSM for 6 displacement ranges and 5 noise levels on five public data sets. It uses the authors' own test program, scans and parameters. All parts pass a criterion fixed before the first run: 239 of 240 values of Fig. 4 agree, 240 of 240 values agree with the authors' raw logs, and `fsm.h` gives the same pose as the published test program. The authors' raw logs of the five data sets, found after the runs, give the same result: they reproduce all 240 values of the figure, and run 1 agrees with 239 of 240 values computed from them. The PLICP results of the figure are explained by one line of the test program that turns the pose a second time (see "PLICP in Fig. 4"); this does not affect the FSM results.

An earlier log (`fourier-scan-matcher__fsm-lidar-odometry.md`) covers the ROS 2 wrapper of the same method on simulated scans.

## Repository

- `include/fsm.h` (header only) is the method; `src/sm.cpp` and `src/sm_node.cpp` are a test program for the 778 scans in `dataset/`. One branch, no issues (open or closed), no licence file.
- The experiments of the paper are in <https://github.com/fourier-scan-matcher/scan-matching-tests> (commit `e219518`, no branches besides `master`, no issues, no licence file): the data sets aces, fr079, intel, mit_csail and mit_killian, the test program `s2msm_node`, and raw logs of FSM, CSM and NDT for the 778 "censi" scans (the bundled ones). For the five data sets this repository holds only a few FSM logs of one configuration, so the demo uses the figure as reference.
- <https://github.com/fourier-scan-matcher/sm-experiments-logs> (commit `4e08b57`, January 2022) holds the raw logs of the paper for all six methods and all five data sets, 10 repetitions. An earlier version of this log said that such logs did not exist; they were found while the pull request was prepared. The demo does not use them; the comparison is in the Result section.
- <https://github.com/fourier-scan-matcher/IROS-2022-paper> holds the LaTeX source and the PDF of the paper.
- Nothing of either repository is copied into our files; the Dockerfile downloads what it needs.

**Same method?** A comparison of all functions of `fsm.h` with the test program (`norm.py`, comments and spaces removed) shows the same text except in: `fmtdbh` (parameters are arguments instead of constants with the same values; the test program restarts at once when all candidate angles leave the map), `generatePose` / `generatePoseWithinMap` / `l2recovery` (the test program has a limit of tries), and one angle-wrapping line written in two ways. Part C below runs both on the same pairs.

## Steps

1. **Paper.** IEEE is behind a paywall. A co-author had a public copy of the submitted manuscript on a personal page at the university; that service is now closed, and the Internet Archive has a copy (8 pages, "submitted to IROS 2022", February 2022). The final paper is also in the authors' repository `IROS-2022-paper`, which was found later. Fig. 4 of the manuscript and the figure of the published paper in the README agree: 120 box edges, mean difference -0.05 pixels (`readme_check.py`; one edge differs by 4.9 pixels, not looked at further).
2. **Setup in the paper** (section V): five data sets, 45402 scans in total; the scan is closed with an arc to make a 360 degree environment; the first pose is random inside it, the second is displaced by up to (0.05 m, 2 deg), (0.10, 4), (0.15, 8.6), (0.20, 17.2), (0.20, 32) or (0.20 m, 45 deg); noise sigma 0.01, 0.03, 0.05, 0.10, 0.20 m on both scans; 360 rays; oversampling 2^0 to 2^3; I = 5 per sampling degree; 10 repetitions. The numbers of scans in `run_experiments_360.sh` add up to exactly 45402.
3. **Values of the paper.** Fig. 4 is a vector drawing, so the quartiles, medians and means were read from its coordinates (`fig4_extract.py`, 60 boxes of FSM; reading error 0.5 drawing units: 1.55 % for orientation, 0.0005 m for position).
4. **Criterion**, written in `docker/demo/compare.py` before the first run (copy in `compare_criterion_before_first_run.py`) and not changed:
   - A: at least 95 % of the 240 values of FSM in Fig. 4 (30 configurations, orientation and position, quartiles, median and mean) agree within 4 standard errors plus the reading error. For a quantile, the test is on the share of our errors below the value of the paper.
   - T: the shares of orientation errors below 0.0625 deg given in the text (72-74 % at sigma 0.01 m, 33-36 % at 0.20 m), 12 configurations, all within 4 standard errors and 0.5 points.
   - B: at least 95 % of the same 240 values agree with the authors' raw logs (`logs/FMT/censi/implm6/100_5_*`), 4 standard errors, no reading error.
   - C: `fsm.h` and the test program give the same pose (1e-6 m and rad) for at least 99 % of the same pairs.
5. **Build.** `apt` rejected `ros-kinetic-csm`: `packages.ros.org/ros.key` is the copy that expired in June 2025; the copy in `ros/rosdistro` is valid until 2030. CMake then stopped with `The imported target "CGAL::CGAL_Qt5" references the file libCGAL_Qt5.so.11.0.1`: the package `libcgal-qt5-11` was added. After that both repositories compile without changes (GCC 5.4, `-Ofast`, 2 jobs).
6. **Random numbers.** The programs take their seeds from `std::random_device`, so two runs are never equal and only distributions can be compared.
7. **Sample size.** A timing run (45 pairs per configuration) gave about 16 ms per match. The paper's 13.6 million matches would need about two days at the rate of run 1, so the long run uses every 8th scan of each data set once: 5676 pairs per configuration instead of 454020. The scans are linked under new numbers and the program is not changed.
8. **NDT baseline.** In the timing run the NDT option of the test program ended with a segmentation fault in 10 of the 30 runs on the intel data (PCL 1.7 of Ubuntu). The cause was not examined and NDT was left out.
9. **Default sample.** The default was first every 100th scan (454 pairs or fewer per configuration). One such run passed narrowly (A 231/240, limit 228, `quick.log`), and the default was then raised to every 25th scan (1815 pairs). A later small run, made for the CSM baseline, failed (A 227/240, `run3_baseline.log`). All values that differed were means of the orientation error, which depend on a few very large errors. Random samples of 450 pairs taken from our own run 1 fail this test of the mean for 5.8 of the 30 values on average, against 1.2 with 5676 pairs (`skew.py`), so the small sample explains it. The criterion stayed the same.

## Result

| Check | Run 1 (long, `full1.log`) | Run 2 (default, `run2_default.log`) | Needed |
| --- | --- | --- | --- |
| Pairs per configuration (A / B) | 5676 / 2334 | 1815 / 778 | paper 454020, raw logs 77800 |
| A: values of Fig. 4 that agree | 239/240 | 235/240 | 228 |
| T: share below 0.0625 deg, sigma 0.01 m | 71.3-74.4 % | 71.2-74.2 % | 72-74 % and tolerance |
| T: share below 0.0625 deg, sigma 0.20 m | 32.6-35.6 % | 32.2-36.1 % | 33-36 % and tolerance |
| B: values of the raw logs that agree | 240/240 | 240/240 | 228 |
| C: equal poses, `fsm.h` and test program | 9014/9020 | 627/627 | 99 % |
| Result | PASS | PASS | |

In part C the 6 different poses are pairs with a recovery, which restarts from a random pose; all 9014 pairs without recovery are equal.

**Check of the final files** (default run of an image built from a fresh clone of the pull-request branch, once, `demo.log`): PASS. A 232/240 (needed 228), T 71.1-75.6 % and 32.8-36.3 %, B 240/240, C 626/627. The 8 values of A that differ are all means of the orientation error, for the reason given in step 9. The one different pose in C has no recovery; it differs by 1.5e-6 m, just above the limit of 1e-6 m, which looks like rounding. The default run is thus close to its limit and could fail by chance; the long run is the stronger test.

Some configurations of run 1 beside Fig. 4 (paper in brackets):

| Displacement | sigma [m] | Orientation median [deg] | Orientation mean [deg] | Position median [m] | Position mean [m] |
| --- | --- | --- | --- | --- | --- |
| 0.05 m, 2 deg | 0.01 | 0.037 (0.038) | 0.063 (0.063) | 0.0030 (0.0031) | 0.0059 (0.0061) |
| 0.05 m, 2 deg | 0.20 | 0.100 (0.101) | 0.241 (0.244) | 0.0309 (0.0307) | 0.0368 (0.0367) |
| 0.20 m, 17.2 deg | 0.05 | 0.052 (0.051) | 0.200 (0.216) | 0.0131 (0.0129) | 0.0243 (0.0240) |
| 0.20 m, 45 deg | 0.01 | 0.040 (0.040) | 0.313 (0.176) | 0.0034 (0.0035) | 0.0103 (0.0100) |
| 0.20 m, 45 deg | 0.20 | 0.120 (0.120) | 0.600 (0.645) | 0.0604 (0.0610) | 0.0759 (0.0768) |

The one value of run 1 that differs is a mean orientation error: 0.083 deg, paper 0.106 deg, at (0.15 m, 8.6 deg), sigma 0.01 m. Averaged over the 30 configurations, the mean orientation error is 0.229 deg (paper 0.237 deg, standard error of ours 0.007 deg).

**Can the test tell methods apart?** With wrong references (`power.log`) run 1 agrees with only 0-15 of the 240 values of the other five methods, and with 12 of 192 values of the next noise level.

**Time per match:** 16.2 ms on this shared host, against 17.7-23.7 ms in the paper and 23.5 ms in the raw logs.

**Raw logs of the five data sets** (`rawlogs.py`, `rawlogs.log`): 454020 errors per configuration and method. The FSM logs give 240 of the 240 values of Fig. 4 within the reading error, so the figure was read correctly. Run 1 against these logs, 4 standard errors and no reading error: 239/240 values agree (the same single miss).

**PLICP in Fig. 4.** Reference [37] of the paper is a list of links (<https://gist.github.com/li9i/c159e282ce5a5ef34500b26c34499c08>) and names Censi's `csm` for PLICP, the library that the CSM option of the test program uses. An earlier version of this log called it another implementation; that was wrong. The author's CSM logs for the five data sets give the PLICP values of the figure (median orientation error 0.94 to 21.5 deg), so the figure shows what was logged. The likely cause is in `Match::csm` (`src/match.cpp`):

- The function first runs GPM (`sm_gpm`, a coarse rotation search with 1 deg bins) and then ICP (`sm_icp`), and both find the full rotation, because both scans are always placed with the same angle. In the public code the line that applies the GPM rotation is commented out, and only the ICP rotation is applied. With both applied, the pose is turned twice and the final error is about the initial displacement, in steps of the GPM bins. The logs show this pattern: at 0.20 m, 17.2 deg, sigma 0.01 m the quartiles are 4.5, 8.5 and 12.5 deg, and the error of a pair follows its initial displacement (correlation 0.88 to 0.96 in blocks of 2000 pairs of aces; at sigma 0.10 m the same after a shift of one row between the pose and error files, `lag.log`).
- **Test** (`csmvar/`, `gpmcmp.py`, `gpmcmp.log`; every 25th scan, 1815 pairs per configuration, 4 standard errors): with that one line active, 240 of 240 values (orientation and position) agree with the author's CSM logs. With the code as published, 0 of 120 orientation and 59 of 120 position values agree. So the runs of January 2022 probably had this line active; no public commit shows it (it is commented out in every version of the file), and only the author can confirm it.
- **Position error of the published option:** the ICP translation is expressed in a frame turned by the displacement angle, and `Match::csm` applies it without turning it back. At 0.20 m, 45 deg, sigma 0.01 m this gives a median of 0.055 m.
- **Each correction applied once** (own change of the two translation lines, ICP rotation as published; `once_cmp.py`, `once_cmp.log`, same scans, 2 of the 150 processes stopped with the GSL error), against the author's FSM logs, 30 configurations, 4 standard errors:

| | PLICP lower | no difference | FSM lower |
| --- | --- | --- | --- |
| Orientation, median | 18 (sigma 0.01 to 0.05 m) | 4 | 8 (sigma 0.10 and 0.20 m) |
| Orientation, mean | 9 | 10 | 11 |
| Position, median | 6 (sigma 0.01 m) | 0 | 24 (sigma 0.03 to 0.20 m) |
| Position, mean | 0 | 3 | 27 |

  The medians of PLICP are then 0.009 to 0.18 deg and 0.002 to 0.108 m (FSM 0.038 to 0.12 deg and 0.003 to 0.061 m). The statement of the paper that the errors of FSM are equal to or lower than those of the best method in every configuration does not hold in this test for the medians at low noise. The mean orientation error of FSM is lower in all 5 noise levels at 45 deg. Whether Fig. 6, which also shows PLICP, is affected was not checked.

**First small run of the CSM option** (point-to-line ICP, at most 454 pairs per configuration, `run3_baseline.log`; one of its 150 processes stopped with `gsl: lu.c:262: ERROR: matrix is singular`, so 29 configurations use all five data sets and one uses four):

- Its orientation errors are far below those of PLICP in Fig. 4: medians of 0.008-0.18 deg against 0.9-21 deg. The PLICP medians of the figure at 17, 32 and 45 deg are close to half of the maximum displacement, the median error of a method that leaves the orientation as it was.
- The authors' own raw logs for the censi scans show the same: CSM median 0.016 deg and FSM 0.045-0.051 deg at sigma 0.01 m.

```
[demo] A, paper Fig. 4: 239/240 values agree (99.6 %)
[demo]   ori median [deg]: 30/30 agree, ours/reference median 0.999, range 0.967..1.023
[demo]   pos median [m]: 30/30 agree, ours/reference median 0.996, range 0.938..1.048
[demo]   differs: ori d=(0.15, 0.15) sigma=0.01 mean: ours 0.08270, reference 0.10600
[demo] B, raw logs of the authors: 240/240 values agree (100.0 %)
[demo] Part C, same pairs: 9014/9020 poses equal (99.93 %); without recovery 9014/9014
[demo] A: PASS, B: PASS, C: PASS, T: PASS
[demo] RESULT: PASS
```

## How to reproduce

```bash
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/fourier-scan-matcher__fsm.git
cd fourier-scan-matcher__fsm
docker build -t osrr/fourier-scan-matcher__fsm:demo .
docker run --rm osrr/fourier-scan-matcher__fsm:demo          # about 15 min
# long run (about 50 min); <out> must be writable by user 1000
docker run --rm -v <out>:/out -e STRIDE=8 -e REPS=3 -e PAIRS=300 osrr/fourier-scan-matcher__fsm:demo
```

Logs, kept on our side, not part of this repository: `build1.log` to `build7.log`, `time1.log`, `time2.log` (timing), `full1.log` and `full1/` (run 1, with the error of every pair), `quick.log`, `run2_default.log`, `run3_baseline.log`, `base/`, `check_final.log` (final image after the CSM option was removed from the demo), `power.log`, `compare_with_baseline.py`, `paper/`, `author_logs/`.

## Limitations / notes

- 1.25 % of the paper's number of pairs in the long run (one pair for every 8th scan). This is enough to see differences of a few per cent in the medians, but the mean orientation error depends on rare large errors and has a standard error of 2-26 % (median 9 %) in run 1 (`meanse.py`).
- Not replicated: NDT, FastGICP, FastVGICP and NDT-PSO of Fig. 4, Figs. 5 and 6, and the laser odometry shown in the presentation.
- The times are only indicative: shared host, two processes at a time.
- For Fig. 4 the program that ran is the authors' test program, not `sm_node`, because it is the program the authors used for the paper and it reads the five data sets by name. `sm_node` has no limit of tries when a scan is too small for a pose 0.5 m from the walls: with a synthetic scan of 0.4 m in all directions it was still searching after 20 s. The 40 smallest scans of the five data sets (by the 90 % quantile of their ranges) all finished normally, so this does not matter for the data of the paper (`hang/`). Part C connects the two.
- The README example uses 2 as first argument and explains that larger displacements need a larger value; the paper, `run_experiments_360.sh` and the raw logs compared here use 5.
- `sm_node` writes no error files unless `LOGS` is defined at compile time, and it does not create the folders (checked at the current master: no file and no message in either case, 14 files with both; `hang/run2.log`). It always prints a summary of the errors. The README does not mention this.
- Our runs used 2 CPU cores and 2 parallel jobs.

## Reviewer note (2026-12-23)

- **Recomputed from the raw errors** of run 1 with a separate script: 5676 pairs per configuration, 239 of the 240 values of Fig. 4 agree, the same single miss, and the same shares below 0.0625 deg (71.3 to 74.4 % and 32.6 to 35.6 %; the text of the paper says 72 to 74 % and 33 to 36 %).
- **Criterion:** `compare.py` differs from the copy saved before the first run only by a removed function that printed baseline values for information. The long run came first and passed; the order of the small runs in step 9 was corrected from the time stamps.
- **Why success, and for what:** the repository contains FSM only, and all the numbers of the paper for FSM in its main experiment are reproduced with the authors' own programs and data. The comparison with NDT, FastGICP, FastVGICP and NDT-PSO was not run, so this log does not confirm that FSM is more accurate than they are; for PLICP see above.
- **PLICP in Fig. 4:** first noted here as a guess from the figure (large orientation errors, small position errors). The check for the pull request found a likely cause, which only the author can confirm; see "PLICP in Fig. 4" above.
