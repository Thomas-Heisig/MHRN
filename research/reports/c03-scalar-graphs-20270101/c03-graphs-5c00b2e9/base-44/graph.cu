#include <math.h>
extern "C" __global__ void mhrn_scalar_tick(const double* in, double* state, double* trace, unsigned int tick, unsigned int* err) {
if (threadIdx.x || blockIdx.x) return;
*err = 0;
double v0 = in[0];
double v1 = in[1];
double v2 = in[2];
double v3 = in[3];
double v4 = in[4];
double v5 = in[5];
double v6 = in[6];
double v7 = in[7];
double v8 = in[8];
double v9 = in[9];
double v10 = in[10];
double v11 = in[11];
double v12 = in[12];
double v13 = in[13];
double v14 = in[14];
double v15 = in[15];
if (v0<0.0 || v0>=2.0 || floor(v0)!=v0) { *err=1; return; }
if (v1<0.0 || v1>=2.0 || floor(v1)!=v1) { *err=1; return; }
if (v2<0.0 || v2>=2.0 || floor(v2)!=v2) { *err=1; return; }
if (v3<0.0 || v3>=2.0 || floor(v3)!=v3) { *err=1; return; }
double v16 = (v0 * 1.0) + (v1 * 2.0) + (v2 * 4.0) + (v3 * 8.0);
if (!isfinite(v16) || fabs(v16)>1e12) { *err=1; return; }
trace[0] = v16;
double v17 = v0;
if (!isfinite(v17) || fabs(v17)>1e12) { *err=2; return; }
trace[1] = v17;
double v18 = v1;
if (!isfinite(v18) || fabs(v18)>1e12) { *err=3; return; }
trace[2] = v18;
double v19 = state[0];
if (!isfinite(v19) || fabs(v19)>1e12) { *err=4; return; }
trace[3] = v19;
double v20 = state[1];
if (!isfinite(v20) || fabs(v20)>1e12) { *err=5; return; }
trace[4] = v20;
double v21 = state[2];
if (!isfinite(v21) || fabs(v21)>1e12) { *err=6; return; }
trace[5] = v21;
double v22 = state[3];
if (!isfinite(v22) || fabs(v22)>1e12) { *err=7; return; }
trace[6] = v22;
double v23 = state[4];
if (!isfinite(v23) || fabs(v23)>1e12) { *err=8; return; }
trace[7] = v23;
double v24 = state[5];
if (!isfinite(v24) || fabs(v24)>1e12) { *err=9; return; }
trace[8] = v24;
double v25 = state[6];
if (!isfinite(v25) || fabs(v25)>1e12) { *err=10; return; }
trace[9] = v25;
double v26 = state[7];
if (!isfinite(v26) || fabs(v26)>1e12) { *err=11; return; }
trace[10] = v26;
double v27 = state[8];
if (!isfinite(v27) || fabs(v27)>1e12) { *err=12; return; }
trace[11] = v27;
double v28 = __dmul_rn(v19, v7);
if (!isfinite(v28) || fabs(v28)>1e12) { *err=13; return; }
trace[12] = v28;
double v29 = __dmul_rn(v20, v8);
if (!isfinite(v29) || fabs(v29)>1e12) { *err=14; return; }
trace[13] = v29;
double v30 = __dmul_rn(v21, v9);
if (!isfinite(v30) || fabs(v30)>1e12) { *err=15; return; }
trace[14] = v30;
double v31 = __dmul_rn(v22, v10);
if (!isfinite(v31) || fabs(v31)>1e12) { *err=16; return; }
trace[15] = v31;
double v32 = __dmul_rn(v23, v11);
if (!isfinite(v32) || fabs(v32)>1e12) { *err=17; return; }
trace[16] = v32;
double v33 = __dmul_rn(v24, v12);
if (!isfinite(v33) || fabs(v33)>1e12) { *err=18; return; }
trace[17] = v33;
double v34 = __dmul_rn(v25, v13);
if (!isfinite(v34) || fabs(v34)>1e12) { *err=19; return; }
trace[18] = v34;
double v35 = __dmul_rn(v26, v14);
if (!isfinite(v35) || fabs(v35)>1e12) { *err=20; return; }
trace[19] = v35;
double v36 = __dmul_rn(v27, v15);
if (!isfinite(v36) || fabs(v36)>1e12) { *err=21; return; }
trace[20] = v36;
double v37 = ((v28 > v5) ? 1.0 : 0.0);
if (!isfinite(v37) || fabs(v37)>1e12) { *err=22; return; }
trace[21] = v37;
double v38 = ((v29 > v5) ? 1.0 : 0.0);
if (!isfinite(v38) || fabs(v38)>1e12) { *err=23; return; }
trace[22] = v38;
double v39 = ((v30 > v5) ? 1.0 : 0.0);
if (!isfinite(v39) || fabs(v39)>1e12) { *err=24; return; }
trace[23] = v39;
double v40 = ((v31 > v5) ? 1.0 : 0.0);
if (!isfinite(v40) || fabs(v40)>1e12) { *err=25; return; }
trace[24] = v40;
double v41 = ((v32 > v5) ? 1.0 : 0.0);
if (!isfinite(v41) || fabs(v41)>1e12) { *err=26; return; }
trace[25] = v41;
double v42 = ((v33 > v5) ? 1.0 : 0.0);
if (!isfinite(v42) || fabs(v42)>1e12) { *err=27; return; }
trace[26] = v42;
double v43 = ((v34 < v5) ? 1.0 : 0.0);
if (!isfinite(v43) || fabs(v43)>1e12) { *err=28; return; }
trace[27] = v43;
double v44 = ((v35 < v5) ? 1.0 : 0.0);
if (!isfinite(v44) || fabs(v44)>1e12) { *err=29; return; }
trace[28] = v44;
double v45 = ((v36 < v5) ? 1.0 : 0.0);
if (!isfinite(v45) || fabs(v45)>1e12) { *err=30; return; }
trace[29] = v45;
if (v37<0.0 || v37>=2.0 || floor(v37)!=v37) { *err=31; return; }
if (v44<0.0 || v44>=2.0 || floor(v44)!=v44) { *err=31; return; }
if (v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=31; return; }
if (v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=31; return; }
double v46 = (v37 * 1.0) + (v44 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
if (!isfinite(v46) || fabs(v46)>1e12) { *err=31; return; }
trace[30] = v46;
if (v38<0.0 || v38>=2.0 || floor(v38)!=v38) { *err=32; return; }
if (v45<0.0 || v45>=2.0 || floor(v45)!=v45) { *err=32; return; }
if (v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=32; return; }
if (v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=32; return; }
double v47 = (v38 * 1.0) + (v45 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
if (!isfinite(v47) || fabs(v47)>1e12) { *err=32; return; }
trace[31] = v47;
if (v39<0.0 || v39>=2.0 || floor(v39)!=v39) { *err=33; return; }
if (v40<0.0 || v40>=2.0 || floor(v40)!=v40) { *err=33; return; }
if (v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=33; return; }
if (v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=33; return; }
double v48 = (v39 * 1.0) + (v40 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
if (!isfinite(v48) || fabs(v48)>1e12) { *err=33; return; }
trace[32] = v48;
if (v41<0.0 || v41>=2.0 || floor(v41)!=v41) { *err=34; return; }
if (v42<0.0 || v42>=2.0 || floor(v42)!=v42) { *err=34; return; }
if (v43<0.0 || v43>=2.0 || floor(v43)!=v43) { *err=34; return; }
if (v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=34; return; }
double v49 = (v41 * 1.0) + (v42 * 2.0) + (v43 * 4.0) + (v4 * 8.0);
if (!isfinite(v49) || fabs(v49)>1e12) { *err=34; return; }
trace[33] = v49;
const double lut34[] = {0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0};
if (v46<0.0 || v46>15.0) { *err=35; return; }
int low34 = (int)floor(v46);
if (v46 != (double)low34) { *err=35; return; }
double v50 = lut34[low34];
if (!isfinite(v50) || fabs(v50)>1e12) { *err=35; return; }
trace[34] = v50;
const double lut35[] = {0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x0.0p+0};
if (v47<0.0 || v47>15.0) { *err=36; return; }
int low35 = (int)floor(v47);
if (v47 != (double)low35) { *err=36; return; }
double v51 = lut35[low35];
if (!isfinite(v51) || fabs(v51)>1e12) { *err=36; return; }
trace[35] = v51;
const double lut36[] = {0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7};
if (v48<0.0 || v48>15.0) { *err=37; return; }
int low36 = (int)floor(v48);
if (v48 != (double)low36) { *err=37; return; }
double v52 = lut36[low36];
if (!isfinite(v52) || fabs(v52)>1e12) { *err=37; return; }
trace[36] = v52;
const double lut37[] = {0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6, 0x0.0p+0, 0x1.9000000000000p+6, 0x1.9000000000000p+6, 0x1.9000000000000p+7, 0x0.0p+0, 0x0.0p+0, 0x0.0p+0, 0x1.9000000000000p+6};
if (v49<0.0 || v49>15.0) { *err=38; return; }
int low37 = (int)floor(v49);
if (v49 != (double)low37) { *err=38; return; }
double v53 = lut37[low37];
if (!isfinite(v53) || fabs(v53)>1e12) { *err=38; return; }
trace[37] = v53;
double v54 = ((v50 > v6) ? 1.0 : 0.0);
if (!isfinite(v54) || fabs(v54)>1e12) { *err=39; return; }
trace[38] = v54;
double v55 = ((v51 > v6) ? 1.0 : 0.0);
if (!isfinite(v55) || fabs(v55)>1e12) { *err=40; return; }
trace[39] = v55;
double v56 = ((v52 > v6) ? 1.0 : 0.0);
if (!isfinite(v56) || fabs(v56)>1e12) { *err=41; return; }
trace[40] = v56;
double v57 = ((v53 > v6) ? 1.0 : 0.0);
if (!isfinite(v57) || fabs(v57)>1e12) { *err=42; return; }
trace[41] = v57;
double v58 = v53;
if (!isfinite(v58) || fabs(v58)>1e12) { *err=43; return; }
trace[42] = v58;
double v59 = (double)tick;
if (!isfinite(v59) || fabs(v59)>1e12) { *err=44; return; }
trace[43] = v59;
state[0] = v17;
state[1] = v18;
state[2] = v54;
state[3] = v55;
state[4] = v54;
state[5] = v55;
state[6] = v56;
state[7] = v56;
state[8] = v56;
}
