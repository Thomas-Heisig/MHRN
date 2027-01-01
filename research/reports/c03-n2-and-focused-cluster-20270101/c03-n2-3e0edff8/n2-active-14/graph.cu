extern "C" __global__ void mhrn_scalar_tick(const double* in, const unsigned char* in_kind, double* state, unsigned char* state_kind, double* trace, unsigned char* trace_kind, unsigned int tick, unsigned int* err) {
if (threadIdx.x || blockIdx.x) return;
*err = 0;
double v0 = in[0];
bool k0 = in_kind[0] != 0;
double v1 = in[1];
bool k1 = in_kind[1] != 0;
double v2 = in[2];
bool k2 = in_kind[2] != 0;
double v3 = in[3];
bool k3 = in_kind[3] != 0;
double v4 = in[4];
bool k4 = in_kind[4] != 0;
double v5 = in[5];
bool k5 = in_kind[5] != 0;
double v6 = in[6];
bool k6 = in_kind[6] != 0;
double v7 = in[7];
bool k7 = in_kind[7] != 0;
double v8 = in[8];
bool k8 = in_kind[8] != 0;
double v9 = in[9];
bool k9 = in_kind[9] != 0;
double v10 = in[10];
bool k10 = in_kind[10] != 0;
double v11 = __dadd_rn(v2, v3);
bool k11 = k2 && k3;
if (k11 && v11 == 0.0) v11 = 0.0;
if (!isfinite(v11) || fabs(v11)>1e12) { *err=1; return; }
trace[0] = v11;
trace_kind[0] = k11;
double v12 = __dadd_rn(__dmul_rn(v11, v5), v7);
bool k12 = k11 && k5 && k7;
if (k12 && v12 == 0.0) v12 = 0.0;
if (!isfinite(v12) || fabs(v12)>1e12) { *err=2; return; }
trace[1] = v12;
trace_kind[1] = k12;
double v13 = ((v12 < v10) ? 1.0 : 0.0);
bool k13 = true;
if (k13 && v13 == 0.0) v13 = 0.0;
if (!isfinite(v13) || fabs(v13)>1e12) { *err=3; return; }
trace[2] = v13;
trace_kind[2] = k13;
double v14 = (v13 != 0.0 ? v10 : v12);
bool k14 = (v13 != 0.0 ? k10 : k12);
if (k14 && v14 == 0.0) v14 = 0.0;
if (!isfinite(v14) || fabs(v14)>1e12) { *err=4; return; }
trace[3] = v14;
trace_kind[3] = k14;
double v15 = ((v14 > v6) ? 1.0 : 0.0);
bool k15 = true;
if (k15 && v15 == 0.0) v15 = 0.0;
if (!isfinite(v15) || fabs(v15)>1e12) { *err=5; return; }
trace[4] = v15;
trace_kind[4] = k15;
double v16 = (v15 != 0.0 ? v6 : v14);
bool k16 = (v15 != 0.0 ? k6 : k14);
if (k16 && v16 == 0.0) v16 = 0.0;
if (!isfinite(v16) || fabs(v16)>1e12) { *err=6; return; }
trace[5] = v16;
trace_kind[5] = k16;
const double lut6[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind6[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v16<0.0 || v16>15.0) { *err=7; return; }
int low6 = (int)floor(v16);
double v17 = (v16 == (double)low6 ? lut6[low6] : __dadd_rn(lut6[low6], __dmul_rn(__dadd_rn(lut6[low6+1], -lut6[low6]), __dadd_rn(v16, -(double)low6))));
bool k17 = (v16 == (double)low6 && lut_kind6[low6]);
if (k17 && v17 == 0.0) v17 = 0.0;
if (!isfinite(v17) || fabs(v17)>1e12) { *err=7; return; }
trace[6] = v17;
trace_kind[6] = k17;
double v18 = __dadd_rn(v17, v0);
bool k18 = k17 && k0;
if (k18 && v18 == 0.0) v18 = 0.0;
if (!isfinite(v18) || fabs(v18)>1e12) { *err=8; return; }
trace[7] = v18;
trace_kind[7] = k18;
double v19 = ((v17 > v1) ? 1.0 : 0.0);
bool k19 = true;
if (k19 && v19 == 0.0) v19 = 0.0;
if (!isfinite(v19) || fabs(v19)>1e12) { *err=9; return; }
trace[8] = v19;
trace_kind[8] = k19;
double v20 = __dadd_rn(__dmul_rn(v18, v8), v4);
bool k20 = k18 && k8 && k4;
if (k20 && v20 == 0.0) v20 = 0.0;
if (!isfinite(v20) || fabs(v20)>1e12) { *err=10; return; }
trace[9] = v20;
trace_kind[9] = k20;
double v21 = ((v20 < v10) ? 1.0 : 0.0);
bool k21 = true;
if (k21 && v21 == 0.0) v21 = 0.0;
if (!isfinite(v21) || fabs(v21)>1e12) { *err=11; return; }
trace[10] = v21;
trace_kind[10] = k21;
double v22 = (v21 != 0.0 ? v10 : v20);
bool k22 = (v21 != 0.0 ? k10 : k20);
if (k22 && v22 == 0.0) v22 = 0.0;
if (!isfinite(v22) || fabs(v22)>1e12) { *err=12; return; }
trace[11] = v22;
trace_kind[11] = k22;
double v23 = ((v22 > v9) ? 1.0 : 0.0);
bool k23 = true;
if (k23 && v23 == 0.0) v23 = 0.0;
if (!isfinite(v23) || fabs(v23)>1e12) { *err=13; return; }
trace[12] = v23;
trace_kind[12] = k23;
double v24 = (v23 != 0.0 ? v9 : v22);
bool k24 = (v23 != 0.0 ? k9 : k22);
if (k24 && v24 == 0.0) v24 = 0.0;
if (!isfinite(v24) || fabs(v24)>1e12) { *err=14; return; }
trace[13] = v24;
trace_kind[13] = k24;
}
