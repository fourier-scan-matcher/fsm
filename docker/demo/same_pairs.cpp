// Gives the same noisy scan pairs to FSMSM::Match::fmtdbh (include/fsm.h of this repository) and to
// Match::fmtdbh (test program of the authors, used for the paper) and writes both errors.
// The pairs are made as in S2MSM::generateMapConfiguration, with a fixed seed for the noise.
#include <match.h>
#include <dataset_utils.h>
#include <scan_completion.h>
#include <fsm.h>

typedef std::tuple<double, double, double> Pose;
typedef std::vector< std::pair<double, double> > Points;

static void noise(std::vector<double>* scan, double sigma, std::mt19937* gen)
{
  std::normal_distribution<double> d(0.0, sigma);
  for (size_t i = 0; i < scan->size(); i++)
  {
    double n;
    do n = d(*gen); while (scan->at(i) + n < 0);
    scan->at(i) += n;
  }
}

static double posError(const Pose& a, const Pose& b)
{
  return hypot(std::get<0>(a) - std::get<0>(b), std::get<1>(a) - std::get<1>(b));
}

static double oriError(const Pose& a, const Pose& b)
{
  double d = std::get<2>(a) - std::get<2>(b);
  Utils::wrapAngle(&d);
  return fabs(d);
}

int main(int argc, char** argv)
{
  if (argc != 9)
  {
    fprintf(stderr, "usage: same_pairs DATASET_DIR FIRST END STEP DXY DT SIGMA SEED\n");
    return 2;
  }
  const std::string dir = argv[1];
  const int first = std::stoi(argv[2]), end = std::stoi(argv[3]), step = std::stoi(argv[4]);
  const double dxy = std::stod(argv[5]), dt = std::stod(argv[6]), sigma = std::stod(argv[7]);
  std::mt19937 gen(std::stoi(argv[8]));
  const unsigned int size = 360, max_tries = 1000;

  double* in = (double*) fftw_malloc(size * sizeof(double));
  double* out = (double*) fftw_malloc(size * sizeof(double));
  fftw_complex* cin = (fftw_complex*) fftw_malloc(size * sizeof(fftw_complex));
  fftw_plan r2r = fftw_plan_r2r_1d(size, in, out, FFTW_R2HC, FFTW_MEASURE);
  fftw_plan c2r = fftw_plan_dft_c2r_1d(size, cin, out, FFTW_MEASURE);

  input_params ip;
  ip.num_iterations = 5; ip.xy_bound = dxy; ip.t_bound = dt;
  ip.sigma_noise_real = sigma; ip.sigma_noise_map = 0.0;
  FSMSM::input_params fp;
  fp.num_iterations = 5; fp.xy_bound = dxy; fp.t_bound = dt;
  fp.sigma_noise_real = sigma; fp.sigma_noise_map = 0.0;
  fp.max_counter = 200; fp.min_magnification_size = 0; fp.max_magnification_size = 3;
  fp.max_recoveries = 10; fp.enforce_terminal_constraint = false; fp.enforce_early_gearup = false;

  for (int i = first; i < end; i += step)
  {
    std::string file = dir + "/dataset_" + std::to_string(i) + ".txt";
    std::vector<char> name(file.begin(), file.end());
    name.push_back('\0');
    std::vector<double> scan;
    Pose origin, ref, sens;
    DatasetUtils::dataset2rangesAndPose(name.data(), &scan, &origin);
    ScanCompletion::completeScan(&scan, 4);
    Points map;
    Utils::scan2points(scan, origin, &map);
    map = X::findExact(origin, map, size);

    unsigned int tries = 0;
    while (!Utils::generatePoseWithinMap(map, 0.5, max_tries, &ref))
      if (++tries > max_tries) { ref = origin; break; }
    double radius = 0.25;
    while (!Utils::generatePose(ref, map, dxy, dt, radius, max_tries, &sens))
      radius -= 0.01;

    std::vector<double> s_ref, s_sens;
    Utils::points2scan(X::findExact(ref, map, size), ref, &s_ref);
    Utils::points2scan(X::findExact(sens, map, size), sens, &s_sens);
    noise(&s_ref, sigma, &gen);
    noise(&s_sens, sigma, &gen);
    Points m;
    Utils::scan2points(s_sens, sens, &m);

    Pose a, b;
    output_params oa;
    FSMSM::output_params ob;
    Match::fmtdbh(s_ref, sens, m, "FMT", r2r, c2r, ip, &oa, &a);
    FSMSM::Match::fmtdbh(s_ref, sens, m, "FSM", r2r, c2r, fp, &ob, &b);
    printf("%d %.9g %.9g %u %.9g %.9g %u %.9g %.9g\n", i,
      posError(ref, a), oriError(ref, a), oa.num_recoveries,
      posError(ref, b), oriError(ref, b), ob.num_recoveries,
      posError(a, b), oriError(a, b));
  }
  return 0;
}
