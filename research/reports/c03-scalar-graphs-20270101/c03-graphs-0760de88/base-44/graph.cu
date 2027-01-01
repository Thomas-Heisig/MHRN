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
double v11 = in[11];
bool k11 = in_kind[11] != 0;
double v12 = in[12];
bool k12 = in_kind[12] != 0;
double v13 = in[13];
bool k13 = in_kind[13] != 0;
double v14 = in[14];
bool k14 = in_kind[14] != 0;
double v15 = in[15];
bool k15 = in_kind[15] != 0;
if (!k0 || v0<0.0 || v0>=2.0 || floor(v0)!=v0) { *err=1; return; }
if (!k1 || v1<0.0 || v1>=2.0 || floor(v1)!=v1) { *err=1; return; }
if (!k2 || v2<0.0 || v2>=2.0 || floor(v2)!=v2) { *err=1; return; }
if (!k3 || v3<0.0 || v3>=2.0 || floor(v3)!=v3) { *err=1; return; }
double v16 = (v0 * 1.0) + (v1 * 2.0) + (v2 * 4.0) + (v3 * 8.0);
bool k16 = true;
if (k16 && v16 == 0.0) v16 = 0.0;
if (!isfinite(v16) || fabs(v16)>1e12) { *err=1; return; }
trace[0] = v16;
trace_kind[0] = k16;
double v17 = v0;
bool k17 = k0;
if (k17 && v17 == 0.0) v17 = 0.0;
if (!isfinite(v17) || fabs(v17)>1e12) { *err=2; return; }
trace[1] = v17;
trace_kind[1] = k17;
double v18 = v1;
bool k18 = k1;
if (k18 && v18 == 0.0) v18 = 0.0;
if (!isfinite(v18) || fabs(v18)>1e12) { *err=3; return; }
trace[2] = v18;
trace_kind[2] = k18;
double v19 = state[0];
bool k19 = state_kind[0] != 0;
if (k19 && v19 == 0.0) v19 = 0.0;
if (!isfinite(v19) || fabs(v19)>1e12) { *err=4; return; }
trace[3] = v19;
trace_kind[3] = k19;
double v20 = state[1];
bool k20 = state_kind[1] != 0;
if (k20 && v20 == 0.0) v20 = 0.0;
if (!isfinite(v20) || fabs(v20)>1e12) { *err=5; return; }
trace[4] = v20;
trace_kind[4] = k20;
double v21 = state[2];
bool k21 = state_kind[2] != 0;
if (k21 && v21 == 0.0) v21 = 0.0;
if (!isfinite(v21) || fabs(v21)>1e12) { *err=6; return; }
trace[5] = v21;
trace_kind[5] = k21;
double v22 = state[3];
bool k22 = state_kind[3] != 0;
if (k22 && v22 == 0.0) v22 = 0.0;
if (!isfinite(v22) || fabs(v22)>1e12) { *err=7; return; }
trace[6] = v22;
trace_kind[6] = k22;
double v23 = state[4];
bool k23 = state_kind[4] != 0;
if (k23 && v23 == 0.0) v23 = 0.0;
if (!isfinite(v23) || fabs(v23)>1e12) { *err=8; return; }
trace[7] = v23;
trace_kind[7] = k23;
double v24 = state[5];
bool k24 = state_kind[5] != 0;
if (k24 && v24 == 0.0) v24 = 0.0;
if (!isfinite(v24) || fabs(v24)>1e12) { *err=9; return; }
trace[8] = v24;
trace_kind[8] = k24;
double v25 = state[6];
bool k25 = state_kind[6] != 0;
if (k25 && v25 == 0.0) v25 = 0.0;
if (!isfinite(v25) || fabs(v25)>1e12) { *err=10; return; }
trace[9] = v25;
trace_kind[9] = k25;
double v26 = state[7];
bool k26 = state_kind[7] != 0;
if (k26 && v26 == 0.0) v26 = 0.0;
if (!isfinite(v26) || fabs(v26)>1e12) { *err=11; return; }
trace[10] = v26;
trace_kind[10] = k26;
double v27 = state[8];
bool k27 = state_kind[8] != 0;
if (k27 && v27 == 0.0) v27 = 0.0;
if (!isfinite(v27) || fabs(v27)>1e12) { *err=12; return; }
trace[11] = v27;
trace_kind[11] = k27;
double v28 = __dmul_rn(v19, v7);
bool k28 = k19 && k7;
if (k28 && v28 == 0.0) v28 = 0.0;
if (!isfinite(v28) || fabs(v28)>1e12) { *err=13; return; }
trace[12] = v28;
trace_kind[12] = k28;
double v29 = __dmul_rn(v20, v8);
bool k29 = k20 && k8;
if (k29 && v29 == 0.0) v29 = 0.0;
if (!isfinite(v29) || fabs(v29)>1e12) { *err=14; return; }
trace[13] = v29;
trace_kind[13] = k29;
double v30 = __dmul_rn(v21, v9);
bool k30 = k21 && k9;
if (k30 && v30 == 0.0) v30 = 0.0;
if (!isfinite(v30) || fabs(v30)>1e12) { *err=15; return; }
trace[14] = v30;
trace_kind[14] = k30;
double v31 = __dmul_rn(v22, v10);
bool k31 = k22 && k10;
if (k31 && v31 == 0.0) v31 = 0.0;
if (!isfinite(v31) || fabs(v31)>1e12) { *err=16; return; }
trace[15] = v31;
trace_kind[15] = k31;
double v32 = __dmul_rn(v23, v11);
bool k32 = k23 && k11;
if (k32 && v32 == 0.0) v32 = 0.0;
if (!isfinite(v32) || fabs(v32)>1e12) { *err=17; return; }
trace[16] = v32;
trace_kind[16] = k32;
double v33 = __dmul_rn(v24, v12);
bool k33 = k24 && k12;
if (k33 && v33 == 0.0) v33 = 0.0;
if (!isfinite(v33) || fabs(v33)>1e12) { *err=18; return; }
trace[17] = v33;
trace_kind[17] = k33;
double v34 = __dmul_rn(v25, v13);
bool k34 = k25 && k13;
if (k34 && v34 == 0.0) v34 = 0.0;
if (!isfinite(v34) || fabs(v34)>1e12) { *err=19; return; }
trace[18] = v34;
trace_kind[18] = k34;
double v35 = __dmul_rn(v26, v14);
bool k35 = k26 && k14;
if (k35 && v35 == 0.0) v35 = 0.0;
if (!isfinite(v35) || fabs(v35)>1e12) { *err=20; return; }
trace[19] = v35;
trace_kind[19] = k35;
double v36 = __dmul_rn(v27, v15);
bool k36 = k27 && k15;
if (k36 && v36 == 0.0) v36 = 0.0;
if (!isfinite(v36) || fabs(v36)>1e12) { *err=21; return; }
trace[20] = v36;
trace_kind[20] = k36;
double v37 = ((v28 > v5) ? 1.0 : 0.0);
bool k37 = true;
if (k37 && v37 == 0.0) v37 = 0.0;
if (!isfinite(v37) || fabs(v37)>1e12) { *err=22; return; }
trace[21] = v37;
trace_kind[21] = k37;
double v38 = ((v29 > v5) ? 1.0 : 0.0);
bool k38 = true;
if (k38 && v38 == 0.0) v38 = 0.0;
if (!isfinite(v38) || fabs(v38)>1e12) { *err=23; return; }
trace[22] = v38;
trace_kind[22] = k38;
double v39 = ((v30 > v5) ? 1.0 : 0.0);
bool k39 = true;
if (k39 && v39 == 0.0) v39 = 0.0;
if (!isfinite(v39) || fabs(v39)>1e12) { *err=24; return; }
trace[23] = v39;
trace_kind[23] = k39;
double v40 = ((v31 > v5) ? 1.0 : 0.0);
bool k40 = true;
if (k40 && v40 == 0.0) v40 = 0.0;
if (!isfinite(v40) || fabs(v40)>1e12) { *err=25; return; }
trace[24] = v40;
trace_kind[24] = k40;
double v41 = ((v32 > v5) ? 1.0 : 0.0);
bool k41 = true;
if (k41 && v41 == 0.0) v41 = 0.0;
if (!isfinite(v41) || fabs(v41)>1e12) { *err=26; return; }
trace[25] = v41;
trace_kind[25] = k41;
double v42 = ((v33 > v5) ? 1.0 : 0.0);
bool k42 = true;
if (k42 && v42 == 0.0) v42 = 0.0;
if (!isfinite(v42) || fabs(v42)>1e12) { *err=27; return; }
trace[26] = v42;
trace_kind[26] = k42;
double v43 = ((v34 < v5) ? 1.0 : 0.0);
bool k43 = true;
if (k43 && v43 == 0.0) v43 = 0.0;
if (!isfinite(v43) || fabs(v43)>1e12) { *err=28; return; }
trace[27] = v43;
trace_kind[27] = k43;
double v44 = ((v35 < v5) ? 1.0 : 0.0);
bool k44 = true;
if (k44 && v44 == 0.0) v44 = 0.0;
if (!isfinite(v44) || fabs(v44)>1e12) { *err=29; return; }
trace[28] = v44;
trace_kind[28] = k44;
double v45 = ((v36 < v5) ? 1.0 : 0.0);
bool k45 = true;
if (k45 && v45 == 0.0) v45 = 0.0;
if (!isfinite(v45) || fabs(v45)>1e12) { *err=30; return; }
trace[29] = v45;
trace_kind[29] = k45;
if (!k37 || v37<0.0 || v37>=2.0 || floor(v37)!=v37) { *err=31; return; }
if (!k44 || v44<0.0 || v44>=2.0 || floor(v44)!=v44) { *err=31; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=31; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=31; return; }
double v46 = (v37 * 1.0) + (v44 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k46 = true;
if (k46 && v46 == 0.0) v46 = 0.0;
if (!isfinite(v46) || fabs(v46)>1e12) { *err=31; return; }
trace[30] = v46;
trace_kind[30] = k46;
if (!k38 || v38<0.0 || v38>=2.0 || floor(v38)!=v38) { *err=32; return; }
if (!k45 || v45<0.0 || v45>=2.0 || floor(v45)!=v45) { *err=32; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=32; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=32; return; }
double v47 = (v38 * 1.0) + (v45 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k47 = true;
if (k47 && v47 == 0.0) v47 = 0.0;
if (!isfinite(v47) || fabs(v47)>1e12) { *err=32; return; }
trace[31] = v47;
trace_kind[31] = k47;
if (!k39 || v39<0.0 || v39>=2.0 || floor(v39)!=v39) { *err=33; return; }
if (!k40 || v40<0.0 || v40>=2.0 || floor(v40)!=v40) { *err=33; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=33; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=33; return; }
double v48 = (v39 * 1.0) + (v40 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k48 = true;
if (k48 && v48 == 0.0) v48 = 0.0;
if (!isfinite(v48) || fabs(v48)>1e12) { *err=33; return; }
trace[32] = v48;
trace_kind[32] = k48;
if (!k41 || v41<0.0 || v41>=2.0 || floor(v41)!=v41) { *err=34; return; }
if (!k42 || v42<0.0 || v42>=2.0 || floor(v42)!=v42) { *err=34; return; }
if (!k43 || v43<0.0 || v43>=2.0 || floor(v43)!=v43) { *err=34; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=34; return; }
double v49 = (v41 * 1.0) + (v42 * 2.0) + (v43 * 4.0) + (v4 * 8.0);
bool k49 = true;
if (k49 && v49 == 0.0) v49 = 0.0;
if (!isfinite(v49) || fabs(v49)>1e12) { *err=34; return; }
trace[33] = v49;
trace_kind[33] = k49;
const double lut34[] = {0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0};
const bool lut_kind34[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v46<0.0 || v46>15.0) { *err=35; return; }
int low34 = (int)floor(v46);
if (v46 != (double)low34) { *err=35; return; }
double v50 = lut34[low34];
bool k50 = lut_kind34[low34];
if (k50 && v50 == 0.0) v50 = 0.0;
if (!isfinite(v50) || fabs(v50)>1e12) { *err=35; return; }
trace[34] = v50;
trace_kind[34] = k50;
const double lut35[] = {0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0};
const bool lut_kind35[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v47<0.0 || v47>15.0) { *err=36; return; }
int low35 = (int)floor(v47);
if (v47 != (double)low35) { *err=36; return; }
double v51 = lut35[low35];
bool k51 = lut_kind35[low35];
if (k51 && v51 == 0.0) v51 = 0.0;
if (!isfinite(v51) || fabs(v51)>1e12) { *err=36; return; }
trace[35] = v51;
trace_kind[35] = k51;
const double lut36[] = {0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7};
const bool lut_kind36[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v48<0.0 || v48>15.0) { *err=37; return; }
int low36 = (int)floor(v48);
if (v48 != (double)low36) { *err=37; return; }
double v52 = lut36[low36];
bool k52 = lut_kind36[low36];
if (k52 && v52 == 0.0) v52 = 0.0;
if (!isfinite(v52) || fabs(v52)>1e12) { *err=37; return; }
trace[36] = v52;
trace_kind[36] = k52;
const double lut37[] = {0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6};
const bool lut_kind37[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v49<0.0 || v49>15.0) { *err=38; return; }
int low37 = (int)floor(v49);
if (v49 != (double)low37) { *err=38; return; }
double v53 = lut37[low37];
bool k53 = lut_kind37[low37];
if (k53 && v53 == 0.0) v53 = 0.0;
if (!isfinite(v53) || fabs(v53)>1e12) { *err=38; return; }
trace[37] = v53;
trace_kind[37] = k53;
double v54 = ((v50 > v6) ? 1.0 : 0.0);
bool k54 = true;
if (k54 && v54 == 0.0) v54 = 0.0;
if (!isfinite(v54) || fabs(v54)>1e12) { *err=39; return; }
trace[38] = v54;
trace_kind[38] = k54;
double v55 = ((v51 > v6) ? 1.0 : 0.0);
bool k55 = true;
if (k55 && v55 == 0.0) v55 = 0.0;
if (!isfinite(v55) || fabs(v55)>1e12) { *err=40; return; }
trace[39] = v55;
trace_kind[39] = k55;
double v56 = ((v52 > v6) ? 1.0 : 0.0);
bool k56 = true;
if (k56 && v56 == 0.0) v56 = 0.0;
if (!isfinite(v56) || fabs(v56)>1e12) { *err=41; return; }
trace[40] = v56;
trace_kind[40] = k56;
double v57 = ((v53 > v6) ? 1.0 : 0.0);
bool k57 = true;
if (k57 && v57 == 0.0) v57 = 0.0;
if (!isfinite(v57) || fabs(v57)>1e12) { *err=42; return; }
trace[41] = v57;
trace_kind[41] = k57;
double v58 = v53;
bool k58 = k53;
if (k58 && v58 == 0.0) v58 = 0.0;
if (!isfinite(v58) || fabs(v58)>1e12) { *err=43; return; }
trace[42] = v58;
trace_kind[42] = k58;
double v59 = (double)tick;
bool k59 = true;
if (k59 && v59 == 0.0) v59 = 0.0;
if (!isfinite(v59) || fabs(v59)>1e12) { *err=44; return; }
trace[43] = v59;
trace_kind[43] = k59;
state[0] = v17;
state_kind[0] = k17;
state[1] = v18;
state_kind[1] = k18;
state[2] = v54;
state_kind[2] = k54;
state[3] = v55;
state_kind[3] = k55;
state[4] = v54;
state_kind[4] = k54;
state[5] = v55;
state_kind[5] = k55;
state[6] = v56;
state_kind[6] = k56;
state[7] = v56;
state_kind[7] = k56;
state[8] = v56;
state_kind[8] = k56;
}
