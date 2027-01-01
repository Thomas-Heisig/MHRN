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
double v16 = in[16];
bool k16 = in_kind[16] != 0;
double v17 = in[17];
bool k17 = in_kind[17] != 0;
double v18 = in[18];
bool k18 = in_kind[18] != 0;
double v19 = in[19];
bool k19 = in_kind[19] != 0;
double v20 = in[20];
bool k20 = in_kind[20] != 0;
double v21 = in[21];
bool k21 = in_kind[21] != 0;
double v22 = in[22];
bool k22 = in_kind[22] != 0;
double v23 = in[23];
bool k23 = in_kind[23] != 0;
if (!k0 || v0<0.0 || v0>=2.0 || floor(v0)!=v0) { *err=1; return; }
if (!k1 || v1<0.0 || v1>=2.0 || floor(v1)!=v1) { *err=1; return; }
if (!k2 || v2<0.0 || v2>=2.0 || floor(v2)!=v2) { *err=1; return; }
if (!k3 || v3<0.0 || v3>=2.0 || floor(v3)!=v3) { *err=1; return; }
double v24 = (v0 * 1.0) + (v1 * 2.0) + (v2 * 4.0) + (v3 * 8.0);
bool k24 = true;
if (k24 && v24 == 0.0) v24 = 0.0;
if (!isfinite(v24) || fabs(v24)>1e12) { *err=1; return; }
trace[0] = v24;
trace_kind[0] = k24;
double v25 = v0;
bool k25 = k0;
if (k25 && v25 == 0.0) v25 = 0.0;
if (!isfinite(v25) || fabs(v25)>1e12) { *err=2; return; }
trace[1] = v25;
trace_kind[1] = k25;
double v26 = v1;
bool k26 = k1;
if (k26 && v26 == 0.0) v26 = 0.0;
if (!isfinite(v26) || fabs(v26)>1e12) { *err=3; return; }
trace[2] = v26;
trace_kind[2] = k26;
double v27 = state[0];
bool k27 = state_kind[0] != 0;
if (k27 && v27 == 0.0) v27 = 0.0;
if (!isfinite(v27) || fabs(v27)>1e12) { *err=4; return; }
trace[3] = v27;
trace_kind[3] = k27;
double v28 = state[1];
bool k28 = state_kind[1] != 0;
if (k28 && v28 == 0.0) v28 = 0.0;
if (!isfinite(v28) || fabs(v28)>1e12) { *err=5; return; }
trace[4] = v28;
trace_kind[4] = k28;
double v29 = state[2];
bool k29 = state_kind[2] != 0;
if (k29 && v29 == 0.0) v29 = 0.0;
if (!isfinite(v29) || fabs(v29)>1e12) { *err=6; return; }
trace[5] = v29;
trace_kind[5] = k29;
double v30 = state[3];
bool k30 = state_kind[3] != 0;
if (k30 && v30 == 0.0) v30 = 0.0;
if (!isfinite(v30) || fabs(v30)>1e12) { *err=7; return; }
trace[6] = v30;
trace_kind[6] = k30;
double v31 = state[4];
bool k31 = state_kind[4] != 0;
if (k31 && v31 == 0.0) v31 = 0.0;
if (!isfinite(v31) || fabs(v31)>1e12) { *err=8; return; }
trace[7] = v31;
trace_kind[7] = k31;
double v32 = state[5];
bool k32 = state_kind[5] != 0;
if (k32 && v32 == 0.0) v32 = 0.0;
if (!isfinite(v32) || fabs(v32)>1e12) { *err=9; return; }
trace[8] = v32;
trace_kind[8] = k32;
double v33 = state[6];
bool k33 = state_kind[6] != 0;
if (k33 && v33 == 0.0) v33 = 0.0;
if (!isfinite(v33) || fabs(v33)>1e12) { *err=10; return; }
trace[9] = v33;
trace_kind[9] = k33;
double v34 = state[7];
bool k34 = state_kind[7] != 0;
if (k34 && v34 == 0.0) v34 = 0.0;
if (!isfinite(v34) || fabs(v34)>1e12) { *err=11; return; }
trace[10] = v34;
trace_kind[10] = k34;
double v35 = state[8];
bool k35 = state_kind[8] != 0;
if (k35 && v35 == 0.0) v35 = 0.0;
if (!isfinite(v35) || fabs(v35)>1e12) { *err=12; return; }
trace[11] = v35;
trace_kind[11] = k35;
double v36 = state[9];
bool k36 = state_kind[9] != 0;
if (k36 && v36 == 0.0) v36 = 0.0;
if (!isfinite(v36) || fabs(v36)>1e12) { *err=13; return; }
trace[12] = v36;
trace_kind[12] = k36;
double v37 = state[10];
bool k37 = state_kind[10] != 0;
if (k37 && v37 == 0.0) v37 = 0.0;
if (!isfinite(v37) || fabs(v37)>1e12) { *err=14; return; }
trace[13] = v37;
trace_kind[13] = k37;
double v38 = state[11];
bool k38 = state_kind[11] != 0;
if (k38 && v38 == 0.0) v38 = 0.0;
if (!isfinite(v38) || fabs(v38)>1e12) { *err=15; return; }
trace[14] = v38;
trace_kind[14] = k38;
double v39 = state[12];
bool k39 = state_kind[12] != 0;
if (k39 && v39 == 0.0) v39 = 0.0;
if (!isfinite(v39) || fabs(v39)>1e12) { *err=16; return; }
trace[15] = v39;
trace_kind[15] = k39;
double v40 = __dmul_rn(v27, v28);
bool k40 = k27 && k28;
if (k40 && v40 == 0.0) v40 = 0.0;
if (!isfinite(v40) || fabs(v40)>1e12) { *err=17; return; }
trace[16] = v40;
trace_kind[16] = k40;
double v41 = __dmul_rn(v29, v30);
bool k41 = k29 && k30;
if (k41 && v41 == 0.0) v41 = 0.0;
if (!isfinite(v41) || fabs(v41)>1e12) { *err=18; return; }
trace[17] = v41;
trace_kind[17] = k41;
double v42 = __dmul_rn(v31, v7);
bool k42 = k31 && k7;
if (k42 && v42 == 0.0) v42 = 0.0;
if (!isfinite(v42) || fabs(v42)>1e12) { *err=19; return; }
trace[18] = v42;
trace_kind[18] = k42;
double v43 = __dmul_rn(v32, v8);
bool k43 = k32 && k8;
if (k43 && v43 == 0.0) v43 = 0.0;
if (!isfinite(v43) || fabs(v43)>1e12) { *err=20; return; }
trace[19] = v43;
trace_kind[19] = k43;
double v44 = __dmul_rn(v33, v34);
bool k44 = k33 && k34;
if (k44 && v44 == 0.0) v44 = 0.0;
if (!isfinite(v44) || fabs(v44)>1e12) { *err=21; return; }
trace[20] = v44;
trace_kind[20] = k44;
double v45 = __dmul_rn(v35, v36);
bool k45 = k35 && k36;
if (k45 && v45 == 0.0) v45 = 0.0;
if (!isfinite(v45) || fabs(v45)>1e12) { *err=22; return; }
trace[21] = v45;
trace_kind[21] = k45;
double v46 = __dmul_rn(v37, v9);
bool k46 = k37 && k9;
if (k46 && v46 == 0.0) v46 = 0.0;
if (!isfinite(v46) || fabs(v46)>1e12) { *err=23; return; }
trace[22] = v46;
trace_kind[22] = k46;
double v47 = __dmul_rn(v38, v10);
bool k47 = k38 && k10;
if (k47 && v47 == 0.0) v47 = 0.0;
if (!isfinite(v47) || fabs(v47)>1e12) { *err=24; return; }
trace[23] = v47;
trace_kind[23] = k47;
double v48 = __dmul_rn(v39, v11);
bool k48 = k39 && k11;
if (k48 && v48 == 0.0) v48 = 0.0;
if (!isfinite(v48) || fabs(v48)>1e12) { *err=25; return; }
trace[24] = v48;
trace_kind[24] = k48;
double v49 = ((v40 > v5) ? 1.0 : 0.0);
bool k49 = true;
if (k49 && v49 == 0.0) v49 = 0.0;
if (!isfinite(v49) || fabs(v49)>1e12) { *err=26; return; }
trace[25] = v49;
trace_kind[25] = k49;
double v50 = ((v41 > v5) ? 1.0 : 0.0);
bool k50 = true;
if (k50 && v50 == 0.0) v50 = 0.0;
if (!isfinite(v50) || fabs(v50)>1e12) { *err=27; return; }
trace[26] = v50;
trace_kind[26] = k50;
double v51 = ((v42 > v5) ? 1.0 : 0.0);
bool k51 = true;
if (k51 && v51 == 0.0) v51 = 0.0;
if (!isfinite(v51) || fabs(v51)>1e12) { *err=28; return; }
trace[27] = v51;
trace_kind[27] = k51;
double v52 = ((v43 > v5) ? 1.0 : 0.0);
bool k52 = true;
if (k52 && v52 == 0.0) v52 = 0.0;
if (!isfinite(v52) || fabs(v52)>1e12) { *err=29; return; }
trace[28] = v52;
trace_kind[28] = k52;
double v53 = ((v44 > v5) ? 1.0 : 0.0);
bool k53 = true;
if (k53 && v53 == 0.0) v53 = 0.0;
if (!isfinite(v53) || fabs(v53)>1e12) { *err=30; return; }
trace[29] = v53;
trace_kind[29] = k53;
double v54 = ((v45 > v5) ? 1.0 : 0.0);
bool k54 = true;
if (k54 && v54 == 0.0) v54 = 0.0;
if (!isfinite(v54) || fabs(v54)>1e12) { *err=31; return; }
trace[30] = v54;
trace_kind[30] = k54;
double v55 = ((v46 < v5) ? 1.0 : 0.0);
bool k55 = true;
if (k55 && v55 == 0.0) v55 = 0.0;
if (!isfinite(v55) || fabs(v55)>1e12) { *err=32; return; }
trace[31] = v55;
trace_kind[31] = k55;
double v56 = ((v47 < v5) ? 1.0 : 0.0);
bool k56 = true;
if (k56 && v56 == 0.0) v56 = 0.0;
if (!isfinite(v56) || fabs(v56)>1e12) { *err=33; return; }
trace[32] = v56;
trace_kind[32] = k56;
double v57 = ((v48 < v5) ? 1.0 : 0.0);
bool k57 = true;
if (k57 && v57 == 0.0) v57 = 0.0;
if (!isfinite(v57) || fabs(v57)>1e12) { *err=34; return; }
trace[33] = v57;
trace_kind[33] = k57;
if (!k49 || v49<0.0 || v49>=2.0 || floor(v49)!=v49) { *err=35; return; }
if (!k56 || v56<0.0 || v56>=2.0 || floor(v56)!=v56) { *err=35; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=35; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=35; return; }
double v58 = (v49 * 1.0) + (v56 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k58 = true;
if (k58 && v58 == 0.0) v58 = 0.0;
if (!isfinite(v58) || fabs(v58)>1e12) { *err=35; return; }
trace[34] = v58;
trace_kind[34] = k58;
double v59 = __dadd_rn(v40, v47);
bool k59 = k40 && k47;
if (k59 && v59 == 0.0) v59 = 0.0;
if (!isfinite(v59) || fabs(v59)>1e12) { *err=36; return; }
trace[35] = v59;
trace_kind[35] = k59;
if (!k50 || v50<0.0 || v50>=2.0 || floor(v50)!=v50) { *err=37; return; }
if (!k57 || v57<0.0 || v57>=2.0 || floor(v57)!=v57) { *err=37; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=37; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=37; return; }
double v60 = (v50 * 1.0) + (v57 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k60 = true;
if (k60 && v60 == 0.0) v60 = 0.0;
if (!isfinite(v60) || fabs(v60)>1e12) { *err=37; return; }
trace[36] = v60;
trace_kind[36] = k60;
double v61 = __dadd_rn(v41, v48);
bool k61 = k41 && k48;
if (k61 && v61 == 0.0) v61 = 0.0;
if (!isfinite(v61) || fabs(v61)>1e12) { *err=38; return; }
trace[37] = v61;
trace_kind[37] = k61;
if (!k51 || v51<0.0 || v51>=2.0 || floor(v51)!=v51) { *err=39; return; }
if (!k52 || v52<0.0 || v52>=2.0 || floor(v52)!=v52) { *err=39; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=39; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=39; return; }
double v62 = (v51 * 1.0) + (v52 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k62 = true;
if (k62 && v62 == 0.0) v62 = 0.0;
if (!isfinite(v62) || fabs(v62)>1e12) { *err=39; return; }
trace[38] = v62;
trace_kind[38] = k62;
double v63 = __dadd_rn(v42, v43);
bool k63 = k42 && k43;
if (k63 && v63 == 0.0) v63 = 0.0;
if (!isfinite(v63) || fabs(v63)>1e12) { *err=40; return; }
trace[39] = v63;
trace_kind[39] = k63;
if (!k53 || v53<0.0 || v53>=2.0 || floor(v53)!=v53) { *err=41; return; }
if (!k54 || v54<0.0 || v54>=2.0 || floor(v54)!=v54) { *err=41; return; }
if (!k55 || v55<0.0 || v55>=2.0 || floor(v55)!=v55) { *err=41; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=41; return; }
double v64 = (v53 * 1.0) + (v54 * 2.0) + (v55 * 4.0) + (v4 * 8.0);
bool k64 = true;
if (k64 && v64 == 0.0) v64 = 0.0;
if (!isfinite(v64) || fabs(v64)>1e12) { *err=41; return; }
trace[40] = v64;
trace_kind[40] = k64;
double v65 = __dadd_rn(v44, v45);
bool k65 = k44 && k45;
if (k65 && v65 == 0.0) v65 = 0.0;
if (!isfinite(v65) || fabs(v65)>1e12) { *err=42; return; }
trace[41] = v65;
trace_kind[41] = k65;
double v66 = __dadd_rn(__dmul_rn(v59, v22), v23);
bool k66 = k59 && k22 && k23;
if (k66 && v66 == 0.0) v66 = 0.0;
if (!isfinite(v66) || fabs(v66)>1e12) { *err=43; return; }
trace[42] = v66;
trace_kind[42] = k66;
double v67 = __dadd_rn(__dmul_rn(v61, v22), v23);
bool k67 = k61 && k22 && k23;
if (k67 && v67 == 0.0) v67 = 0.0;
if (!isfinite(v67) || fabs(v67)>1e12) { *err=44; return; }
trace[43] = v67;
trace_kind[43] = k67;
double v68 = __dadd_rn(__dmul_rn(v63, v22), v23);
bool k68 = k63 && k22 && k23;
if (k68 && v68 == 0.0) v68 = 0.0;
if (!isfinite(v68) || fabs(v68)>1e12) { *err=45; return; }
trace[44] = v68;
trace_kind[44] = k68;
double v69 = __dadd_rn(v65, v46);
bool k69 = k65 && k46;
if (k69 && v69 == 0.0) v69 = 0.0;
if (!isfinite(v69) || fabs(v69)>1e12) { *err=46; return; }
trace[45] = v69;
trace_kind[45] = k69;
double v70 = ((v66 < v5) ? 1.0 : 0.0);
bool k70 = true;
if (k70 && v70 == 0.0) v70 = 0.0;
if (!isfinite(v70) || fabs(v70)>1e12) { *err=47; return; }
trace[46] = v70;
trace_kind[46] = k70;
double v71 = ((v67 < v5) ? 1.0 : 0.0);
bool k71 = true;
if (k71 && v71 == 0.0) v71 = 0.0;
if (!isfinite(v71) || fabs(v71)>1e12) { *err=48; return; }
trace[47] = v71;
trace_kind[47] = k71;
double v72 = ((v68 < v5) ? 1.0 : 0.0);
bool k72 = true;
if (k72 && v72 == 0.0) v72 = 0.0;
if (!isfinite(v72) || fabs(v72)>1e12) { *err=49; return; }
trace[48] = v72;
trace_kind[48] = k72;
double v73 = __dadd_rn(__dmul_rn(v69, v22), v23);
bool k73 = k69 && k22 && k23;
if (k73 && v73 == 0.0) v73 = 0.0;
if (!isfinite(v73) || fabs(v73)>1e12) { *err=50; return; }
trace[49] = v73;
trace_kind[49] = k73;
double v74 = (v70 != 0.0 ? v5 : v66);
bool k74 = (v70 != 0.0 ? k5 : k66);
if (k74 && v74 == 0.0) v74 = 0.0;
if (!isfinite(v74) || fabs(v74)>1e12) { *err=51; return; }
trace[50] = v74;
trace_kind[50] = k74;
double v75 = (v71 != 0.0 ? v5 : v67);
bool k75 = (v71 != 0.0 ? k5 : k67);
if (k75 && v75 == 0.0) v75 = 0.0;
if (!isfinite(v75) || fabs(v75)>1e12) { *err=52; return; }
trace[51] = v75;
trace_kind[51] = k75;
double v76 = (v72 != 0.0 ? v5 : v68);
bool k76 = (v72 != 0.0 ? k5 : k68);
if (k76 && v76 == 0.0) v76 = 0.0;
if (!isfinite(v76) || fabs(v76)>1e12) { *err=53; return; }
trace[52] = v76;
trace_kind[52] = k76;
double v77 = ((v73 < v5) ? 1.0 : 0.0);
bool k77 = true;
if (k77 && v77 == 0.0) v77 = 0.0;
if (!isfinite(v77) || fabs(v77)>1e12) { *err=54; return; }
trace[53] = v77;
trace_kind[53] = k77;
double v78 = ((v74 > v21) ? 1.0 : 0.0);
bool k78 = true;
if (k78 && v78 == 0.0) v78 = 0.0;
if (!isfinite(v78) || fabs(v78)>1e12) { *err=55; return; }
trace[54] = v78;
trace_kind[54] = k78;
double v79 = ((v75 > v21) ? 1.0 : 0.0);
bool k79 = true;
if (k79 && v79 == 0.0) v79 = 0.0;
if (!isfinite(v79) || fabs(v79)>1e12) { *err=56; return; }
trace[55] = v79;
trace_kind[55] = k79;
double v80 = ((v76 > v21) ? 1.0 : 0.0);
bool k80 = true;
if (k80 && v80 == 0.0) v80 = 0.0;
if (!isfinite(v80) || fabs(v80)>1e12) { *err=57; return; }
trace[56] = v80;
trace_kind[56] = k80;
double v81 = (v77 != 0.0 ? v5 : v73);
bool k81 = (v77 != 0.0 ? k5 : k73);
if (k81 && v81 == 0.0) v81 = 0.0;
if (!isfinite(v81) || fabs(v81)>1e12) { *err=58; return; }
trace[57] = v81;
trace_kind[57] = k81;
double v82 = (v78 != 0.0 ? v21 : v74);
bool k82 = (v78 != 0.0 ? k21 : k74);
if (k82 && v82 == 0.0) v82 = 0.0;
if (!isfinite(v82) || fabs(v82)>1e12) { *err=59; return; }
trace[58] = v82;
trace_kind[58] = k82;
double v83 = (v79 != 0.0 ? v21 : v75);
bool k83 = (v79 != 0.0 ? k21 : k75);
if (k83 && v83 == 0.0) v83 = 0.0;
if (!isfinite(v83) || fabs(v83)>1e12) { *err=60; return; }
trace[59] = v83;
trace_kind[59] = k83;
double v84 = (v80 != 0.0 ? v21 : v76);
bool k84 = (v80 != 0.0 ? k21 : k76);
if (k84 && v84 == 0.0) v84 = 0.0;
if (!isfinite(v84) || fabs(v84)>1e12) { *err=61; return; }
trace[60] = v84;
trace_kind[60] = k84;
double v85 = ((v81 > v21) ? 1.0 : 0.0);
bool k85 = true;
if (k85 && v85 == 0.0) v85 = 0.0;
if (!isfinite(v85) || fabs(v85)>1e12) { *err=62; return; }
trace[61] = v85;
trace_kind[61] = k85;
const double lut62[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind62[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v82<0.0 || v82>15.0) { *err=63; return; }
int low62 = (int)floor(v82);
double v86 = (v82 == (double)low62 ? lut62[low62] : __dadd_rn(lut62[low62], __dmul_rn(__dadd_rn(lut62[low62+1], -lut62[low62]), __dadd_rn(v82, -(double)low62))));
bool k86 = (v82 == (double)low62 && lut_kind62[low62]);
if (k86 && v86 == 0.0) v86 = 0.0;
if (!isfinite(v86) || fabs(v86)>1e12) { *err=63; return; }
trace[62] = v86;
trace_kind[62] = k86;
const double lut63[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind63[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v83<0.0 || v83>15.0) { *err=64; return; }
int low63 = (int)floor(v83);
double v87 = (v83 == (double)low63 ? lut63[low63] : __dadd_rn(lut63[low63], __dmul_rn(__dadd_rn(lut63[low63+1], -lut63[low63]), __dadd_rn(v83, -(double)low63))));
bool k87 = (v83 == (double)low63 && lut_kind63[low63]);
if (k87 && v87 == 0.0) v87 = 0.0;
if (!isfinite(v87) || fabs(v87)>1e12) { *err=64; return; }
trace[63] = v87;
trace_kind[63] = k87;
const double lut64[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind64[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v84<0.0 || v84>15.0) { *err=65; return; }
int low64 = (int)floor(v84);
double v88 = (v84 == (double)low64 ? lut64[low64] : __dadd_rn(lut64[low64], __dmul_rn(__dadd_rn(lut64[low64+1], -lut64[low64]), __dadd_rn(v84, -(double)low64))));
bool k88 = (v84 == (double)low64 && lut_kind64[low64]);
if (k88 && v88 == 0.0) v88 = 0.0;
if (!isfinite(v88) || fabs(v88)>1e12) { *err=65; return; }
trace[64] = v88;
trace_kind[64] = k88;
double v89 = (v85 != 0.0 ? v21 : v81);
bool k89 = (v85 != 0.0 ? k21 : k81);
if (k89 && v89 == 0.0) v89 = 0.0;
if (!isfinite(v89) || fabs(v89)>1e12) { *err=66; return; }
trace[65] = v89;
trace_kind[65] = k89;
double v90 = ((v86 > v6) ? 1.0 : 0.0);
bool k90 = true;
if (k90 && v90 == 0.0) v90 = 0.0;
if (!isfinite(v90) || fabs(v90)>1e12) { *err=67; return; }
trace[66] = v90;
trace_kind[66] = k90;
double v91 = ((v87 > v6) ? 1.0 : 0.0);
bool k91 = true;
if (k91 && v91 == 0.0) v91 = 0.0;
if (!isfinite(v91) || fabs(v91)>1e12) { *err=68; return; }
trace[67] = v91;
trace_kind[67] = k91;
double v92 = ((v88 > v6) ? 1.0 : 0.0);
bool k92 = true;
if (k92 && v92 == 0.0) v92 = 0.0;
if (!isfinite(v92) || fabs(v92)>1e12) { *err=69; return; }
trace[68] = v92;
trace_kind[68] = k92;
const double lut69[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind69[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v89<0.0 || v89>15.0) { *err=70; return; }
int low69 = (int)floor(v89);
double v93 = (v89 == (double)low69 ? lut69[low69] : __dadd_rn(lut69[low69], __dmul_rn(__dadd_rn(lut69[low69+1], -lut69[low69]), __dadd_rn(v89, -(double)low69))));
bool k93 = (v89 == (double)low69 && lut_kind69[low69]);
if (k93 && v93 == 0.0) v93 = 0.0;
if (!isfinite(v93) || fabs(v93)>1e12) { *err=70; return; }
trace[69] = v93;
trace_kind[69] = k93;
double v94 = ((v93 > v6) ? 1.0 : 0.0);
bool k94 = true;
if (k94 && v94 == 0.0) v94 = 0.0;
if (!isfinite(v94) || fabs(v94)>1e12) { *err=71; return; }
trace[70] = v94;
trace_kind[70] = k94;
double v95 = state[13];
bool k95 = state_kind[13] != 0;
if (k95 && v95 == 0.0) v95 = 0.0;
if (!isfinite(v95) || fabs(v95)>1e12) { *err=72; return; }
trace[71] = v95;
trace_kind[71] = k95;
double v96 = state[14];
bool k96 = state_kind[14] != 0;
if (k96 && v96 == 0.0) v96 = 0.0;
if (!isfinite(v96) || fabs(v96)>1e12) { *err=73; return; }
trace[72] = v96;
trace_kind[72] = k96;
double v97 = state[15];
bool k97 = state_kind[15] != 0;
if (k97 && v97 == 0.0) v97 = 0.0;
if (!isfinite(v97) || fabs(v97)>1e12) { *err=74; return; }
trace[73] = v97;
trace_kind[73] = k97;
double v98 = __dmul_rn(v17, v18);
bool k98 = k17 && k18;
if (k98 && v98 == 0.0) v98 = 0.0;
if (!isfinite(v98) || fabs(v98)>1e12) { *err=75; return; }
trace[74] = v98;
trace_kind[74] = k98;
double v99 = state[16];
bool k99 = state_kind[16] != 0;
if (k99 && v99 == 0.0) v99 = 0.0;
if (!isfinite(v99) || fabs(v99)>1e12) { *err=76; return; }
trace[75] = v99;
trace_kind[75] = k99;
double v100 = state[17];
bool k100 = state_kind[17] != 0;
if (k100 && v100 == 0.0) v100 = 0.0;
if (!isfinite(v100) || fabs(v100)>1e12) { *err=77; return; }
trace[76] = v100;
trace_kind[76] = k100;
double v101 = state[18];
bool k101 = state_kind[18] != 0;
if (k101 && v101 == 0.0) v101 = 0.0;
if (!isfinite(v101) || fabs(v101)>1e12) { *err=78; return; }
trace[77] = v101;
trace_kind[77] = k101;
double v102 = __dmul_rn(v17, v18);
bool k102 = k17 && k18;
if (k102 && v102 == 0.0) v102 = 0.0;
if (!isfinite(v102) || fabs(v102)>1e12) { *err=79; return; }
trace[78] = v102;
trace_kind[78] = k102;
double v103 = state[19];
bool k103 = state_kind[19] != 0;
if (k103 && v103 == 0.0) v103 = 0.0;
if (!isfinite(v103) || fabs(v103)>1e12) { *err=80; return; }
trace[79] = v103;
trace_kind[79] = k103;
double v104 = state[20];
bool k104 = state_kind[20] != 0;
if (k104 && v104 == 0.0) v104 = 0.0;
if (!isfinite(v104) || fabs(v104)>1e12) { *err=81; return; }
trace[80] = v104;
trace_kind[80] = k104;
double v105 = state[21];
bool k105 = state_kind[21] != 0;
if (k105 && v105 == 0.0) v105 = 0.0;
if (!isfinite(v105) || fabs(v105)>1e12) { *err=82; return; }
trace[81] = v105;
trace_kind[81] = k105;
double v106 = __dmul_rn(v17, v18);
bool k106 = k17 && k18;
if (k106 && v106 == 0.0) v106 = 0.0;
if (!isfinite(v106) || fabs(v106)>1e12) { *err=83; return; }
trace[82] = v106;
trace_kind[82] = k106;
double v107 = state[22];
bool k107 = state_kind[22] != 0;
if (k107 && v107 == 0.0) v107 = 0.0;
if (!isfinite(v107) || fabs(v107)>1e12) { *err=84; return; }
trace[83] = v107;
trace_kind[83] = k107;
double v108 = state[23];
bool k108 = state_kind[23] != 0;
if (k108 && v108 == 0.0) v108 = 0.0;
if (!isfinite(v108) || fabs(v108)>1e12) { *err=85; return; }
trace[84] = v108;
trace_kind[84] = k108;
double v109 = state[24];
bool k109 = state_kind[24] != 0;
if (k109 && v109 == 0.0) v109 = 0.0;
if (!isfinite(v109) || fabs(v109)>1e12) { *err=86; return; }
trace[85] = v109;
trace_kind[85] = k109;
double v110 = __dmul_rn(v17, v18);
bool k110 = k17 && k18;
if (k110 && v110 == 0.0) v110 = 0.0;
if (!isfinite(v110) || fabs(v110)>1e12) { *err=87; return; }
trace[86] = v110;
trace_kind[86] = k110;
double v111 = __dmul_rn(v96, v27);
bool k111 = k96 && k27;
if (k111 && v111 == 0.0) v111 = 0.0;
if (!isfinite(v111) || fabs(v111)>1e12) { *err=88; return; }
trace[87] = v111;
trace_kind[87] = k111;
double v112 = __dmul_rn(v97, v90);
bool k112 = k97 && k90;
if (k112 && v112 == 0.0) v112 = 0.0;
if (!isfinite(v112) || fabs(v112)>1e12) { *err=89; return; }
trace[88] = v112;
trace_kind[88] = k112;
double v113 = __dadd_rn(__dmul_rn(v96, v15), v90);
bool k113 = k96 && k15 && k90;
if (k113 && v113 == 0.0) v113 = 0.0;
if (!isfinite(v113) || fabs(v113)>1e12) { *err=90; return; }
trace[89] = v113;
trace_kind[89] = k113;
double v114 = __dadd_rn(__dmul_rn(v97, v15), v27);
bool k114 = k97 && k15 && k27;
if (k114 && v114 == 0.0) v114 = 0.0;
if (!isfinite(v114) || fabs(v114)>1e12) { *err=91; return; }
trace[90] = v114;
trace_kind[90] = k114;
double v115 = __dmul_rn(v100, v29);
bool k115 = k100 && k29;
if (k115 && v115 == 0.0) v115 = 0.0;
if (!isfinite(v115) || fabs(v115)>1e12) { *err=92; return; }
trace[91] = v115;
trace_kind[91] = k115;
double v116 = __dmul_rn(v101, v91);
bool k116 = k101 && k91;
if (k116 && v116 == 0.0) v116 = 0.0;
if (!isfinite(v116) || fabs(v116)>1e12) { *err=93; return; }
trace[92] = v116;
trace_kind[92] = k116;
double v117 = __dadd_rn(__dmul_rn(v100, v15), v91);
bool k117 = k100 && k15 && k91;
if (k117 && v117 == 0.0) v117 = 0.0;
if (!isfinite(v117) || fabs(v117)>1e12) { *err=94; return; }
trace[93] = v117;
trace_kind[93] = k117;
double v118 = __dadd_rn(__dmul_rn(v101, v15), v29);
bool k118 = k101 && k15 && k29;
if (k118 && v118 == 0.0) v118 = 0.0;
if (!isfinite(v118) || fabs(v118)>1e12) { *err=95; return; }
trace[94] = v118;
trace_kind[94] = k118;
double v119 = __dmul_rn(v104, v33);
bool k119 = k104 && k33;
if (k119 && v119 == 0.0) v119 = 0.0;
if (!isfinite(v119) || fabs(v119)>1e12) { *err=96; return; }
trace[95] = v119;
trace_kind[95] = k119;
double v120 = __dmul_rn(v105, v94);
bool k120 = k105 && k94;
if (k120 && v120 == 0.0) v120 = 0.0;
if (!isfinite(v120) || fabs(v120)>1e12) { *err=97; return; }
trace[96] = v120;
trace_kind[96] = k120;
double v121 = __dadd_rn(__dmul_rn(v104, v15), v94);
bool k121 = k104 && k15 && k94;
if (k121 && v121 == 0.0) v121 = 0.0;
if (!isfinite(v121) || fabs(v121)>1e12) { *err=98; return; }
trace[97] = v121;
trace_kind[97] = k121;
double v122 = __dadd_rn(__dmul_rn(v105, v15), v33);
bool k122 = k105 && k15 && k33;
if (k122 && v122 == 0.0) v122 = 0.0;
if (!isfinite(v122) || fabs(v122)>1e12) { *err=99; return; }
trace[98] = v122;
trace_kind[98] = k122;
double v123 = __dmul_rn(v108, v35);
bool k123 = k108 && k35;
if (k123 && v123 == 0.0) v123 = 0.0;
if (!isfinite(v123) || fabs(v123)>1e12) { *err=100; return; }
trace[99] = v123;
trace_kind[99] = k123;
double v124 = __dmul_rn(v109, v94);
bool k124 = k109 && k94;
if (k124 && v124 == 0.0) v124 = 0.0;
if (!isfinite(v124) || fabs(v124)>1e12) { *err=101; return; }
trace[100] = v124;
trace_kind[100] = k124;
double v125 = __dadd_rn(__dmul_rn(v108, v15), v94);
bool k125 = k108 && k15 && k94;
if (k125 && v125 == 0.0) v125 = 0.0;
if (!isfinite(v125) || fabs(v125)>1e12) { *err=102; return; }
trace[101] = v125;
trace_kind[101] = k125;
double v126 = __dadd_rn(__dmul_rn(v109, v15), v35);
bool k126 = k109 && k15 && k35;
if (k126 && v126 == 0.0) v126 = 0.0;
if (!isfinite(v126) || fabs(v126)>1e12) { *err=103; return; }
trace[102] = v126;
trace_kind[102] = k126;
double v127 = __dmul_rn(v111, v14);
bool k127 = k111 && k14;
if (k127 && v127 == 0.0) v127 = 0.0;
if (!isfinite(v127) || fabs(v127)>1e12) { *err=104; return; }
trace[103] = v127;
trace_kind[103] = k127;
double v128 = __dmul_rn(v112, v13);
bool k128 = k112 && k13;
if (k128 && v128 == 0.0) v128 = 0.0;
if (!isfinite(v128) || fabs(v128)>1e12) { *err=105; return; }
trace[104] = v128;
trace_kind[104] = k128;
double v129 = __dmul_rn(v115, v14);
bool k129 = k115 && k14;
if (k129 && v129 == 0.0) v129 = 0.0;
if (!isfinite(v129) || fabs(v129)>1e12) { *err=106; return; }
trace[105] = v129;
trace_kind[105] = k129;
double v130 = __dmul_rn(v116, v13);
bool k130 = k116 && k13;
if (k130 && v130 == 0.0) v130 = 0.0;
if (!isfinite(v130) || fabs(v130)>1e12) { *err=107; return; }
trace[106] = v130;
trace_kind[106] = k130;
double v131 = __dmul_rn(v119, v14);
bool k131 = k119 && k14;
if (k131 && v131 == 0.0) v131 = 0.0;
if (!isfinite(v131) || fabs(v131)>1e12) { *err=108; return; }
trace[107] = v131;
trace_kind[107] = k131;
double v132 = __dmul_rn(v120, v13);
bool k132 = k120 && k13;
if (k132 && v132 == 0.0) v132 = 0.0;
if (!isfinite(v132) || fabs(v132)>1e12) { *err=109; return; }
trace[108] = v132;
trace_kind[108] = k132;
double v133 = __dmul_rn(v123, v14);
bool k133 = k123 && k14;
if (k133 && v133 == 0.0) v133 = 0.0;
if (!isfinite(v133) || fabs(v133)>1e12) { *err=110; return; }
trace[109] = v133;
trace_kind[109] = k133;
double v134 = __dmul_rn(v124, v13);
bool k134 = k124 && k13;
if (k134 && v134 == 0.0) v134 = 0.0;
if (!isfinite(v134) || fabs(v134)>1e12) { *err=111; return; }
trace[110] = v134;
trace_kind[110] = k134;
double v135 = __dmul_rn(v127, v12);
bool k135 = k127 && k12;
if (k135 && v135 == 0.0) v135 = 0.0;
if (!isfinite(v135) || fabs(v135)>1e12) { *err=112; return; }
trace[111] = v135;
trace_kind[111] = k135;
double v136 = __dmul_rn(v129, v12);
bool k136 = k129 && k12;
if (k136 && v136 == 0.0) v136 = 0.0;
if (!isfinite(v136) || fabs(v136)>1e12) { *err=113; return; }
trace[112] = v136;
trace_kind[112] = k136;
double v137 = __dmul_rn(v131, v12);
bool k137 = k131 && k12;
if (k137 && v137 == 0.0) v137 = 0.0;
if (!isfinite(v137) || fabs(v137)>1e12) { *err=114; return; }
trace[113] = v137;
trace_kind[113] = k137;
double v138 = __dmul_rn(v133, v12);
bool k138 = k133 && k12;
if (k138 && v138 == 0.0) v138 = 0.0;
if (!isfinite(v138) || fabs(v138)>1e12) { *err=115; return; }
trace[114] = v138;
trace_kind[114] = k138;
double v139 = __dadd_rn(v128, v135);
bool k139 = k128 && k135;
if (k139 && v139 == 0.0) v139 = 0.0;
if (!isfinite(v139) || fabs(v139)>1e12) { *err=116; return; }
trace[115] = v139;
trace_kind[115] = k139;
double v140 = __dadd_rn(v130, v136);
bool k140 = k130 && k136;
if (k140 && v140 == 0.0) v140 = 0.0;
if (!isfinite(v140) || fabs(v140)>1e12) { *err=117; return; }
trace[116] = v140;
trace_kind[116] = k140;
double v141 = __dadd_rn(v132, v137);
bool k141 = k132 && k137;
if (k141 && v141 == 0.0) v141 = 0.0;
if (!isfinite(v141) || fabs(v141)>1e12) { *err=118; return; }
trace[117] = v141;
trace_kind[117] = k141;
double v142 = __dadd_rn(v134, v138);
bool k142 = k134 && k138;
if (k142 && v142 == 0.0) v142 = 0.0;
if (!isfinite(v142) || fabs(v142)>1e12) { *err=119; return; }
trace[118] = v142;
trace_kind[118] = k142;
double v143 = __dadd_rn(__dmul_rn(v95, v16), v139);
bool k143 = k95 && k16 && k139;
if (k143 && v143 == 0.0) v143 = 0.0;
if (!isfinite(v143) || fabs(v143)>1e12) { *err=120; return; }
trace[119] = v143;
trace_kind[119] = k143;
double v144 = __dadd_rn(__dmul_rn(v99, v16), v140);
bool k144 = k99 && k16 && k140;
if (k144 && v144 == 0.0) v144 = 0.0;
if (!isfinite(v144) || fabs(v144)>1e12) { *err=121; return; }
trace[120] = v144;
trace_kind[120] = k144;
double v145 = __dadd_rn(__dmul_rn(v103, v16), v141);
bool k145 = k103 && k16 && k141;
if (k145 && v145 == 0.0) v145 = 0.0;
if (!isfinite(v145) || fabs(v145)>1e12) { *err=122; return; }
trace[121] = v145;
trace_kind[121] = k145;
double v146 = __dadd_rn(__dmul_rn(v107, v16), v142);
bool k146 = k107 && k16 && k142;
if (k146 && v146 == 0.0) v146 = 0.0;
if (!isfinite(v146) || fabs(v146)>1e12) { *err=123; return; }
trace[122] = v146;
trace_kind[122] = k146;
double v147 = __dmul_rn(v143, v98);
bool k147 = k143 && k98;
if (k147 && v147 == 0.0) v147 = 0.0;
if (!isfinite(v147) || fabs(v147)>1e12) { *err=124; return; }
trace[123] = v147;
trace_kind[123] = k147;
double v148 = __dmul_rn(v144, v102);
bool k148 = k144 && k102;
if (k148 && v148 == 0.0) v148 = 0.0;
if (!isfinite(v148) || fabs(v148)>1e12) { *err=125; return; }
trace[124] = v148;
trace_kind[124] = k148;
double v149 = __dmul_rn(v145, v106);
bool k149 = k145 && k106;
if (k149 && v149 == 0.0) v149 = 0.0;
if (!isfinite(v149) || fabs(v149)>1e12) { *err=126; return; }
trace[125] = v149;
trace_kind[125] = k149;
double v150 = __dmul_rn(v146, v110);
bool k150 = k146 && k110;
if (k150 && v150 == 0.0) v150 = 0.0;
if (!isfinite(v150) || fabs(v150)>1e12) { *err=127; return; }
trace[126] = v150;
trace_kind[126] = k150;
double v151 = __dadd_rn(v28, v147);
bool k151 = k28 && k147;
if (k151 && v151 == 0.0) v151 = 0.0;
if (!isfinite(v151) || fabs(v151)>1e12) { *err=128; return; }
trace[127] = v151;
trace_kind[127] = k151;
double v152 = __dadd_rn(v30, v148);
bool k152 = k30 && k148;
if (k152 && v152 == 0.0) v152 = 0.0;
if (!isfinite(v152) || fabs(v152)>1e12) { *err=129; return; }
trace[128] = v152;
trace_kind[128] = k152;
double v153 = __dadd_rn(v34, v149);
bool k153 = k34 && k149;
if (k153 && v153 == 0.0) v153 = 0.0;
if (!isfinite(v153) || fabs(v153)>1e12) { *err=130; return; }
trace[129] = v153;
trace_kind[129] = k153;
double v154 = __dadd_rn(v36, v150);
bool k154 = k36 && k150;
if (k154 && v154 == 0.0) v154 = 0.0;
if (!isfinite(v154) || fabs(v154)>1e12) { *err=131; return; }
trace[130] = v154;
trace_kind[130] = k154;
double v155 = ((v151 < v19) ? 1.0 : 0.0);
bool k155 = true;
if (k155 && v155 == 0.0) v155 = 0.0;
if (!isfinite(v155) || fabs(v155)>1e12) { *err=132; return; }
trace[131] = v155;
trace_kind[131] = k155;
double v156 = ((v152 < v19) ? 1.0 : 0.0);
bool k156 = true;
if (k156 && v156 == 0.0) v156 = 0.0;
if (!isfinite(v156) || fabs(v156)>1e12) { *err=133; return; }
trace[132] = v156;
trace_kind[132] = k156;
double v157 = ((v153 < v19) ? 1.0 : 0.0);
bool k157 = true;
if (k157 && v157 == 0.0) v157 = 0.0;
if (!isfinite(v157) || fabs(v157)>1e12) { *err=134; return; }
trace[133] = v157;
trace_kind[133] = k157;
double v158 = ((v154 < v19) ? 1.0 : 0.0);
bool k158 = true;
if (k158 && v158 == 0.0) v158 = 0.0;
if (!isfinite(v158) || fabs(v158)>1e12) { *err=135; return; }
trace[134] = v158;
trace_kind[134] = k158;
double v159 = (v155 != 0.0 ? v19 : v151);
bool k159 = (v155 != 0.0 ? k19 : k151);
if (k159 && v159 == 0.0) v159 = 0.0;
if (!isfinite(v159) || fabs(v159)>1e12) { *err=136; return; }
trace[135] = v159;
trace_kind[135] = k159;
double v160 = (v156 != 0.0 ? v19 : v152);
bool k160 = (v156 != 0.0 ? k19 : k152);
if (k160 && v160 == 0.0) v160 = 0.0;
if (!isfinite(v160) || fabs(v160)>1e12) { *err=137; return; }
trace[136] = v160;
trace_kind[136] = k160;
double v161 = (v157 != 0.0 ? v19 : v153);
bool k161 = (v157 != 0.0 ? k19 : k153);
if (k161 && v161 == 0.0) v161 = 0.0;
if (!isfinite(v161) || fabs(v161)>1e12) { *err=138; return; }
trace[137] = v161;
trace_kind[137] = k161;
double v162 = (v158 != 0.0 ? v19 : v154);
bool k162 = (v158 != 0.0 ? k19 : k154);
if (k162 && v162 == 0.0) v162 = 0.0;
if (!isfinite(v162) || fabs(v162)>1e12) { *err=139; return; }
trace[138] = v162;
trace_kind[138] = k162;
double v163 = ((v159 > v20) ? 1.0 : 0.0);
bool k163 = true;
if (k163 && v163 == 0.0) v163 = 0.0;
if (!isfinite(v163) || fabs(v163)>1e12) { *err=140; return; }
trace[139] = v163;
trace_kind[139] = k163;
double v164 = ((v160 > v20) ? 1.0 : 0.0);
bool k164 = true;
if (k164 && v164 == 0.0) v164 = 0.0;
if (!isfinite(v164) || fabs(v164)>1e12) { *err=141; return; }
trace[140] = v164;
trace_kind[140] = k164;
double v165 = ((v161 > v20) ? 1.0 : 0.0);
bool k165 = true;
if (k165 && v165 == 0.0) v165 = 0.0;
if (!isfinite(v165) || fabs(v165)>1e12) { *err=142; return; }
trace[141] = v165;
trace_kind[141] = k165;
double v166 = ((v162 > v20) ? 1.0 : 0.0);
bool k166 = true;
if (k166 && v166 == 0.0) v166 = 0.0;
if (!isfinite(v166) || fabs(v166)>1e12) { *err=143; return; }
trace[142] = v166;
trace_kind[142] = k166;
double v167 = (v163 != 0.0 ? v20 : v159);
bool k167 = (v163 != 0.0 ? k20 : k159);
if (k167 && v167 == 0.0) v167 = 0.0;
if (!isfinite(v167) || fabs(v167)>1e12) { *err=144; return; }
trace[143] = v167;
trace_kind[143] = k167;
double v168 = (v164 != 0.0 ? v20 : v160);
bool k168 = (v164 != 0.0 ? k20 : k160);
if (k168 && v168 == 0.0) v168 = 0.0;
if (!isfinite(v168) || fabs(v168)>1e12) { *err=145; return; }
trace[144] = v168;
trace_kind[144] = k168;
double v169 = (v165 != 0.0 ? v20 : v161);
bool k169 = (v165 != 0.0 ? k20 : k161);
if (k169 && v169 == 0.0) v169 = 0.0;
if (!isfinite(v169) || fabs(v169)>1e12) { *err=146; return; }
trace[145] = v169;
trace_kind[145] = k169;
double v170 = (v166 != 0.0 ? v20 : v162);
bool k170 = (v166 != 0.0 ? k20 : k162);
if (k170 && v170 == 0.0) v170 = 0.0;
if (!isfinite(v170) || fabs(v170)>1e12) { *err=147; return; }
trace[146] = v170;
trace_kind[146] = k170;
double v171 = v93;
bool k171 = k93;
if (k171 && v171 == 0.0) v171 = 0.0;
if (!isfinite(v171) || fabs(v171)>1e12) { *err=148; return; }
trace[147] = v171;
trace_kind[147] = k171;
double v172 = (double)tick;
bool k172 = true;
if (k172 && v172 == 0.0) v172 = 0.0;
if (!isfinite(v172) || fabs(v172)>1e12) { *err=149; return; }
trace[148] = v172;
trace_kind[148] = k172;
state[0] = v25;
state_kind[0] = k25;
state[1] = v167;
state_kind[1] = k167;
state[2] = v26;
state_kind[2] = k26;
state[3] = v168;
state_kind[3] = k168;
state[4] = v90;
state_kind[4] = k90;
state[5] = v91;
state_kind[5] = k91;
state[6] = v90;
state_kind[6] = k90;
state[7] = v169;
state_kind[7] = k169;
state[8] = v91;
state_kind[8] = k91;
state[9] = v170;
state_kind[9] = k170;
state[10] = v92;
state_kind[10] = k92;
state[11] = v92;
state_kind[11] = k92;
state[12] = v92;
state_kind[12] = k92;
state[13] = v143;
state_kind[13] = k143;
state[14] = v113;
state_kind[14] = k113;
state[15] = v114;
state_kind[15] = k114;
state[16] = v144;
state_kind[16] = k144;
state[17] = v117;
state_kind[17] = k117;
state[18] = v118;
state_kind[18] = k118;
state[19] = v145;
state_kind[19] = k145;
state[20] = v121;
state_kind[20] = k121;
state[21] = v122;
state_kind[21] = k122;
state[22] = v146;
state_kind[22] = k146;
state[23] = v125;
state_kind[23] = k125;
state[24] = v126;
state_kind[24] = k126;
}
