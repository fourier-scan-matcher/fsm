# Runs the matcher of this repository and that of the authors' test program on the same scan pairs.
cmake_minimum_required(VERSION 3.5)
project(same_pairs CXX)
set(T /opt/scan-matching-tests)
add_compile_options(-std=c++11 -Ofast)
find_package(PkgConfig REQUIRED)
pkg_check_modules(csm REQUIRED csm)
find_package(CGAL REQUIRED)
find_package(PCL 1.7 REQUIRED)
include_directories(${T}/include ${CMAKE_SOURCE_DIR}/../../include ${csm_INCLUDE_DIRS}
  ${PCL_INCLUDE_DIRS} /usr/include/eigen3)
link_directories(${csm_LIBRARY_DIRS} ${PCL_LIBRARY_DIRS} ${T}/build)
add_definitions(${PCL_DEFINITIONS})
add_executable(same_pairs same_pairs.cpp)
target_link_libraries(same_pairs match_lib cs2msm_lib gpm_lib translation_lib rotation_lib find_lib
  dft_utils_lib dataset_utils_lib scan_completion_lib intersections_lib utils_lib
  ${csm_LIBRARIES} ${PCL_LIBRARIES} CGAL::CGAL CGAL::CGAL_Core fftw3)
