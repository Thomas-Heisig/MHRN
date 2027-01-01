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
double v24 = in[24];
bool k24 = in_kind[24] != 0;
double v25 = in[25];
bool k25 = in_kind[25] != 0;
if (!k0 || v0<0.0 || v0>=2.0 || floor(v0)!=v0) { *err=1; return; }
if (!k1 || v1<0.0 || v1>=2.0 || floor(v1)!=v1) { *err=1; return; }
if (!k2 || v2<0.0 || v2>=2.0 || floor(v2)!=v2) { *err=1; return; }
if (!k3 || v3<0.0 || v3>=2.0 || floor(v3)!=v3) { *err=1; return; }
double v26 = (v0 * 1.0) + (v1 * 2.0) + (v2 * 4.0) + (v3 * 8.0);
bool k26 = true;
if (k26 && v26 == 0.0) v26 = 0.0;
if (!isfinite(v26) || fabs(v26)>1e12) { *err=1; return; }
trace[0] = v26;
trace_kind[0] = k26;
double v27 = v0;
bool k27 = k0;
if (k27 && v27 == 0.0) v27 = 0.0;
if (!isfinite(v27) || fabs(v27)>1e12) { *err=2; return; }
trace[1] = v27;
trace_kind[1] = k27;
double v28 = v1;
bool k28 = k1;
if (k28 && v28 == 0.0) v28 = 0.0;
if (!isfinite(v28) || fabs(v28)>1e12) { *err=3; return; }
trace[2] = v28;
trace_kind[2] = k28;
double v29 = state[0];
bool k29 = state_kind[0] != 0;
if (k29 && v29 == 0.0) v29 = 0.0;
if (!isfinite(v29) || fabs(v29)>1e12) { *err=4; return; }
trace[3] = v29;
trace_kind[3] = k29;
double v30 = state[1];
bool k30 = state_kind[1] != 0;
if (k30 && v30 == 0.0) v30 = 0.0;
if (!isfinite(v30) || fabs(v30)>1e12) { *err=5; return; }
trace[4] = v30;
trace_kind[4] = k30;
double v31 = state[2];
bool k31 = state_kind[2] != 0;
if (k31 && v31 == 0.0) v31 = 0.0;
if (!isfinite(v31) || fabs(v31)>1e12) { *err=6; return; }
trace[5] = v31;
trace_kind[5] = k31;
double v32 = state[3];
bool k32 = state_kind[3] != 0;
if (k32 && v32 == 0.0) v32 = 0.0;
if (!isfinite(v32) || fabs(v32)>1e12) { *err=7; return; }
trace[6] = v32;
trace_kind[6] = k32;
double v33 = state[4];
bool k33 = state_kind[4] != 0;
if (k33 && v33 == 0.0) v33 = 0.0;
if (!isfinite(v33) || fabs(v33)>1e12) { *err=8; return; }
trace[7] = v33;
trace_kind[7] = k33;
double v34 = state[5];
bool k34 = state_kind[5] != 0;
if (k34 && v34 == 0.0) v34 = 0.0;
if (!isfinite(v34) || fabs(v34)>1e12) { *err=9; return; }
trace[8] = v34;
trace_kind[8] = k34;
double v35 = state[6];
bool k35 = state_kind[6] != 0;
if (k35 && v35 == 0.0) v35 = 0.0;
if (!isfinite(v35) || fabs(v35)>1e12) { *err=10; return; }
trace[9] = v35;
trace_kind[9] = k35;
double v36 = state[7];
bool k36 = state_kind[7] != 0;
if (k36 && v36 == 0.0) v36 = 0.0;
if (!isfinite(v36) || fabs(v36)>1e12) { *err=11; return; }
trace[10] = v36;
trace_kind[10] = k36;
double v37 = state[8];
bool k37 = state_kind[8] != 0;
if (k37 && v37 == 0.0) v37 = 0.0;
if (!isfinite(v37) || fabs(v37)>1e12) { *err=12; return; }
trace[11] = v37;
trace_kind[11] = k37;
double v38 = state[9];
bool k38 = state_kind[9] != 0;
if (k38 && v38 == 0.0) v38 = 0.0;
if (!isfinite(v38) || fabs(v38)>1e12) { *err=13; return; }
trace[12] = v38;
trace_kind[12] = k38;
double v39 = state[10];
bool k39 = state_kind[10] != 0;
if (k39 && v39 == 0.0) v39 = 0.0;
if (!isfinite(v39) || fabs(v39)>1e12) { *err=14; return; }
trace[13] = v39;
trace_kind[13] = k39;
double v40 = __dmul_rn(v29, v30);
bool k40 = k29 && k30;
if (k40 && v40 == 0.0) v40 = 0.0;
if (!isfinite(v40) || fabs(v40)>1e12) { *err=15; return; }
trace[14] = v40;
trace_kind[14] = k40;
double v41 = __dmul_rn(v31, v32);
bool k41 = k31 && k32;
if (k41 && v41 == 0.0) v41 = 0.0;
if (!isfinite(v41) || fabs(v41)>1e12) { *err=16; return; }
trace[15] = v41;
trace_kind[15] = k41;
double v42 = __dmul_rn(v33, v7);
bool k42 = k33 && k7;
if (k42 && v42 == 0.0) v42 = 0.0;
if (!isfinite(v42) || fabs(v42)>1e12) { *err=17; return; }
trace[16] = v42;
trace_kind[16] = k42;
double v43 = __dmul_rn(v34, v8);
bool k43 = k34 && k8;
if (k43 && v43 == 0.0) v43 = 0.0;
if (!isfinite(v43) || fabs(v43)>1e12) { *err=18; return; }
trace[17] = v43;
trace_kind[17] = k43;
double v44 = __dmul_rn(v35, v24);
bool k44 = k35 && k24;
if (k44 && v44 == 0.0) v44 = 0.0;
if (!isfinite(v44) || fabs(v44)>1e12) { *err=19; return; }
trace[18] = v44;
trace_kind[18] = k44;
double v45 = __dmul_rn(v36, v25);
bool k45 = k36 && k25;
if (k45 && v45 == 0.0) v45 = 0.0;
if (!isfinite(v45) || fabs(v45)>1e12) { *err=20; return; }
trace[19] = v45;
trace_kind[19] = k45;
double v46 = __dmul_rn(v37, v9);
bool k46 = k37 && k9;
if (k46 && v46 == 0.0) v46 = 0.0;
if (!isfinite(v46) || fabs(v46)>1e12) { *err=21; return; }
trace[20] = v46;
trace_kind[20] = k46;
double v47 = __dmul_rn(v38, v10);
bool k47 = k38 && k10;
if (k47 && v47 == 0.0) v47 = 0.0;
if (!isfinite(v47) || fabs(v47)>1e12) { *err=22; return; }
trace[21] = v47;
trace_kind[21] = k47;
double v48 = __dmul_rn(v39, v11);
bool k48 = k39 && k11;
if (k48 && v48 == 0.0) v48 = 0.0;
if (!isfinite(v48) || fabs(v48)>1e12) { *err=23; return; }
trace[22] = v48;
trace_kind[22] = k48;
double v49 = ((v40 > v5) ? 1.0 : 0.0);
bool k49 = true;
if (k49 && v49 == 0.0) v49 = 0.0;
if (!isfinite(v49) || fabs(v49)>1e12) { *err=24; return; }
trace[23] = v49;
trace_kind[23] = k49;
double v50 = ((v41 > v5) ? 1.0 : 0.0);
bool k50 = true;
if (k50 && v50 == 0.0) v50 = 0.0;
if (!isfinite(v50) || fabs(v50)>1e12) { *err=25; return; }
trace[24] = v50;
trace_kind[24] = k50;
double v51 = ((v42 > v5) ? 1.0 : 0.0);
bool k51 = true;
if (k51 && v51 == 0.0) v51 = 0.0;
if (!isfinite(v51) || fabs(v51)>1e12) { *err=26; return; }
trace[25] = v51;
trace_kind[25] = k51;
double v52 = ((v43 > v5) ? 1.0 : 0.0);
bool k52 = true;
if (k52 && v52 == 0.0) v52 = 0.0;
if (!isfinite(v52) || fabs(v52)>1e12) { *err=27; return; }
trace[26] = v52;
trace_kind[26] = k52;
double v53 = ((v44 > v5) ? 1.0 : 0.0);
bool k53 = true;
if (k53 && v53 == 0.0) v53 = 0.0;
if (!isfinite(v53) || fabs(v53)>1e12) { *err=28; return; }
trace[27] = v53;
trace_kind[27] = k53;
double v54 = ((v45 > v5) ? 1.0 : 0.0);
bool k54 = true;
if (k54 && v54 == 0.0) v54 = 0.0;
if (!isfinite(v54) || fabs(v54)>1e12) { *err=29; return; }
trace[28] = v54;
trace_kind[28] = k54;
double v55 = ((v46 < v5) ? 1.0 : 0.0);
bool k55 = true;
if (k55 && v55 == 0.0) v55 = 0.0;
if (!isfinite(v55) || fabs(v55)>1e12) { *err=30; return; }
trace[29] = v55;
trace_kind[29] = k55;
double v56 = ((v47 < v5) ? 1.0 : 0.0);
bool k56 = true;
if (k56 && v56 == 0.0) v56 = 0.0;
if (!isfinite(v56) || fabs(v56)>1e12) { *err=31; return; }
trace[30] = v56;
trace_kind[30] = k56;
double v57 = ((v48 < v5) ? 1.0 : 0.0);
bool k57 = true;
if (k57 && v57 == 0.0) v57 = 0.0;
if (!isfinite(v57) || fabs(v57)>1e12) { *err=32; return; }
trace[31] = v57;
trace_kind[31] = k57;
if (!k49 || v49<0.0 || v49>=2.0 || floor(v49)!=v49) { *err=33; return; }
if (!k56 || v56<0.0 || v56>=2.0 || floor(v56)!=v56) { *err=33; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=33; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=33; return; }
double v58 = (v49 * 1.0) + (v56 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k58 = true;
if (k58 && v58 == 0.0) v58 = 0.0;
if (!isfinite(v58) || fabs(v58)>1e12) { *err=33; return; }
trace[32] = v58;
trace_kind[32] = k58;
double v59 = __dadd_rn(v40, v47);
bool k59 = k40 && k47;
if (k59 && v59 == 0.0) v59 = 0.0;
if (!isfinite(v59) || fabs(v59)>1e12) { *err=34; return; }
trace[33] = v59;
trace_kind[33] = k59;
if (!k50 || v50<0.0 || v50>=2.0 || floor(v50)!=v50) { *err=35; return; }
if (!k57 || v57<0.0 || v57>=2.0 || floor(v57)!=v57) { *err=35; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=35; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=35; return; }
double v60 = (v50 * 1.0) + (v57 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k60 = true;
if (k60 && v60 == 0.0) v60 = 0.0;
if (!isfinite(v60) || fabs(v60)>1e12) { *err=35; return; }
trace[34] = v60;
trace_kind[34] = k60;
double v61 = __dadd_rn(v41, v48);
bool k61 = k41 && k48;
if (k61 && v61 == 0.0) v61 = 0.0;
if (!isfinite(v61) || fabs(v61)>1e12) { *err=36; return; }
trace[35] = v61;
trace_kind[35] = k61;
if (!k51 || v51<0.0 || v51>=2.0 || floor(v51)!=v51) { *err=37; return; }
if (!k52 || v52<0.0 || v52>=2.0 || floor(v52)!=v52) { *err=37; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=37; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=37; return; }
double v62 = (v51 * 1.0) + (v52 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k62 = true;
if (k62 && v62 == 0.0) v62 = 0.0;
if (!isfinite(v62) || fabs(v62)>1e12) { *err=37; return; }
trace[36] = v62;
trace_kind[36] = k62;
double v63 = __dadd_rn(v42, v43);
bool k63 = k42 && k43;
if (k63 && v63 == 0.0) v63 = 0.0;
if (!isfinite(v63) || fabs(v63)>1e12) { *err=38; return; }
trace[37] = v63;
trace_kind[37] = k63;
if (!k53 || v53<0.0 || v53>=2.0 || floor(v53)!=v53) { *err=39; return; }
if (!k54 || v54<0.0 || v54>=2.0 || floor(v54)!=v54) { *err=39; return; }
if (!k55 || v55<0.0 || v55>=2.0 || floor(v55)!=v55) { *err=39; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=39; return; }
double v64 = (v53 * 1.0) + (v54 * 2.0) + (v55 * 4.0) + (v4 * 8.0);
bool k64 = true;
if (k64 && v64 == 0.0) v64 = 0.0;
if (!isfinite(v64) || fabs(v64)>1e12) { *err=39; return; }
trace[38] = v64;
trace_kind[38] = k64;
double v65 = __dadd_rn(v44, v45);
bool k65 = k44 && k45;
if (k65 && v65 == 0.0) v65 = 0.0;
if (!isfinite(v65) || fabs(v65)>1e12) { *err=40; return; }
trace[39] = v65;
trace_kind[39] = k65;
double v66 = __dadd_rn(__dmul_rn(v59, v22), v23);
bool k66 = k59 && k22 && k23;
if (k66 && v66 == 0.0) v66 = 0.0;
if (!isfinite(v66) || fabs(v66)>1e12) { *err=41; return; }
trace[40] = v66;
trace_kind[40] = k66;
double v67 = __dadd_rn(__dmul_rn(v61, v22), v23);
bool k67 = k61 && k22 && k23;
if (k67 && v67 == 0.0) v67 = 0.0;
if (!isfinite(v67) || fabs(v67)>1e12) { *err=42; return; }
trace[41] = v67;
trace_kind[41] = k67;
double v68 = __dadd_rn(__dmul_rn(v63, v22), v23);
bool k68 = k63 && k22 && k23;
if (k68 && v68 == 0.0) v68 = 0.0;
if (!isfinite(v68) || fabs(v68)>1e12) { *err=43; return; }
trace[42] = v68;
trace_kind[42] = k68;
double v69 = __dadd_rn(v65, v46);
bool k69 = k65 && k46;
if (k69 && v69 == 0.0) v69 = 0.0;
if (!isfinite(v69) || fabs(v69)>1e12) { *err=44; return; }
trace[43] = v69;
trace_kind[43] = k69;
double v70 = ((v66 < v5) ? 1.0 : 0.0);
bool k70 = true;
if (k70 && v70 == 0.0) v70 = 0.0;
if (!isfinite(v70) || fabs(v70)>1e12) { *err=45; return; }
trace[44] = v70;
trace_kind[44] = k70;
double v71 = ((v67 < v5) ? 1.0 : 0.0);
bool k71 = true;
if (k71 && v71 == 0.0) v71 = 0.0;
if (!isfinite(v71) || fabs(v71)>1e12) { *err=46; return; }
trace[45] = v71;
trace_kind[45] = k71;
double v72 = ((v68 < v5) ? 1.0 : 0.0);
bool k72 = true;
if (k72 && v72 == 0.0) v72 = 0.0;
if (!isfinite(v72) || fabs(v72)>1e12) { *err=47; return; }
trace[46] = v72;
trace_kind[46] = k72;
double v73 = __dadd_rn(__dmul_rn(v69, v22), v23);
bool k73 = k69 && k22 && k23;
if (k73 && v73 == 0.0) v73 = 0.0;
if (!isfinite(v73) || fabs(v73)>1e12) { *err=48; return; }
trace[47] = v73;
trace_kind[47] = k73;
double v74 = (v70 != 0.0 ? v5 : v66);
bool k74 = (v70 != 0.0 ? k5 : k66);
if (k74 && v74 == 0.0) v74 = 0.0;
if (!isfinite(v74) || fabs(v74)>1e12) { *err=49; return; }
trace[48] = v74;
trace_kind[48] = k74;
double v75 = (v71 != 0.0 ? v5 : v67);
bool k75 = (v71 != 0.0 ? k5 : k67);
if (k75 && v75 == 0.0) v75 = 0.0;
if (!isfinite(v75) || fabs(v75)>1e12) { *err=50; return; }
trace[49] = v75;
trace_kind[49] = k75;
double v76 = (v72 != 0.0 ? v5 : v68);
bool k76 = (v72 != 0.0 ? k5 : k68);
if (k76 && v76 == 0.0) v76 = 0.0;
if (!isfinite(v76) || fabs(v76)>1e12) { *err=51; return; }
trace[50] = v76;
trace_kind[50] = k76;
double v77 = ((v73 < v5) ? 1.0 : 0.0);
bool k77 = true;
if (k77 && v77 == 0.0) v77 = 0.0;
if (!isfinite(v77) || fabs(v77)>1e12) { *err=52; return; }
trace[51] = v77;
trace_kind[51] = k77;
double v78 = ((v74 > v21) ? 1.0 : 0.0);
bool k78 = true;
if (k78 && v78 == 0.0) v78 = 0.0;
if (!isfinite(v78) || fabs(v78)>1e12) { *err=53; return; }
trace[52] = v78;
trace_kind[52] = k78;
double v79 = ((v75 > v21) ? 1.0 : 0.0);
bool k79 = true;
if (k79 && v79 == 0.0) v79 = 0.0;
if (!isfinite(v79) || fabs(v79)>1e12) { *err=54; return; }
trace[53] = v79;
trace_kind[53] = k79;
double v80 = ((v76 > v21) ? 1.0 : 0.0);
bool k80 = true;
if (k80 && v80 == 0.0) v80 = 0.0;
if (!isfinite(v80) || fabs(v80)>1e12) { *err=55; return; }
trace[54] = v80;
trace_kind[54] = k80;
double v81 = (v77 != 0.0 ? v5 : v73);
bool k81 = (v77 != 0.0 ? k5 : k73);
if (k81 && v81 == 0.0) v81 = 0.0;
if (!isfinite(v81) || fabs(v81)>1e12) { *err=56; return; }
trace[55] = v81;
trace_kind[55] = k81;
double v82 = (v78 != 0.0 ? v21 : v74);
bool k82 = (v78 != 0.0 ? k21 : k74);
if (k82 && v82 == 0.0) v82 = 0.0;
if (!isfinite(v82) || fabs(v82)>1e12) { *err=57; return; }
trace[56] = v82;
trace_kind[56] = k82;
double v83 = (v79 != 0.0 ? v21 : v75);
bool k83 = (v79 != 0.0 ? k21 : k75);
if (k83 && v83 == 0.0) v83 = 0.0;
if (!isfinite(v83) || fabs(v83)>1e12) { *err=58; return; }
trace[57] = v83;
trace_kind[57] = k83;
double v84 = (v80 != 0.0 ? v21 : v76);
bool k84 = (v80 != 0.0 ? k21 : k76);
if (k84 && v84 == 0.0) v84 = 0.0;
if (!isfinite(v84) || fabs(v84)>1e12) { *err=59; return; }
trace[58] = v84;
trace_kind[58] = k84;
double v85 = ((v81 > v21) ? 1.0 : 0.0);
bool k85 = true;
if (k85 && v85 == 0.0) v85 = 0.0;
if (!isfinite(v85) || fabs(v85)>1e12) { *err=60; return; }
trace[59] = v85;
trace_kind[59] = k85;
const double lut60[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind60[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v82<0.0 || v82>15.0) { *err=61; return; }
int low60 = (int)floor(v82);
double v86 = (v82 == (double)low60 ? lut60[low60] : __dadd_rn(lut60[low60], __dmul_rn(__dadd_rn(lut60[low60+1], -lut60[low60]), __dadd_rn(v82, -(double)low60))));
bool k86 = (v82 == (double)low60 && lut_kind60[low60]);
if (k86 && v86 == 0.0) v86 = 0.0;
if (!isfinite(v86) || fabs(v86)>1e12) { *err=61; return; }
trace[60] = v86;
trace_kind[60] = k86;
const double lut61[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind61[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v83<0.0 || v83>15.0) { *err=62; return; }
int low61 = (int)floor(v83);
double v87 = (v83 == (double)low61 ? lut61[low61] : __dadd_rn(lut61[low61], __dmul_rn(__dadd_rn(lut61[low61+1], -lut61[low61]), __dadd_rn(v83, -(double)low61))));
bool k87 = (v83 == (double)low61 && lut_kind61[low61]);
if (k87 && v87 == 0.0) v87 = 0.0;
if (!isfinite(v87) || fabs(v87)>1e12) { *err=62; return; }
trace[61] = v87;
trace_kind[61] = k87;
const double lut62[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind62[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v84<0.0 || v84>15.0) { *err=63; return; }
int low62 = (int)floor(v84);
double v88 = (v84 == (double)low62 ? lut62[low62] : __dadd_rn(lut62[low62], __dmul_rn(__dadd_rn(lut62[low62+1], -lut62[low62]), __dadd_rn(v84, -(double)low62))));
bool k88 = (v84 == (double)low62 && lut_kind62[low62]);
if (k88 && v88 == 0.0) v88 = 0.0;
if (!isfinite(v88) || fabs(v88)>1e12) { *err=63; return; }
trace[62] = v88;
trace_kind[62] = k88;
double v89 = (v85 != 0.0 ? v21 : v81);
bool k89 = (v85 != 0.0 ? k21 : k81);
if (k89 && v89 == 0.0) v89 = 0.0;
if (!isfinite(v89) || fabs(v89)>1e12) { *err=64; return; }
trace[63] = v89;
trace_kind[63] = k89;
double v90 = ((v86 > v6) ? 1.0 : 0.0);
bool k90 = true;
if (k90 && v90 == 0.0) v90 = 0.0;
if (!isfinite(v90) || fabs(v90)>1e12) { *err=65; return; }
trace[64] = v90;
trace_kind[64] = k90;
double v91 = ((v87 > v6) ? 1.0 : 0.0);
bool k91 = true;
if (k91 && v91 == 0.0) v91 = 0.0;
if (!isfinite(v91) || fabs(v91)>1e12) { *err=66; return; }
trace[65] = v91;
trace_kind[65] = k91;
double v92 = ((v88 > v6) ? 1.0 : 0.0);
bool k92 = true;
if (k92 && v92 == 0.0) v92 = 0.0;
if (!isfinite(v92) || fabs(v92)>1e12) { *err=67; return; }
trace[66] = v92;
trace_kind[66] = k92;
const double lut67[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind67[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v89<0.0 || v89>15.0) { *err=68; return; }
int low67 = (int)floor(v89);
double v93 = (v89 == (double)low67 ? lut67[low67] : __dadd_rn(lut67[low67], __dmul_rn(__dadd_rn(lut67[low67+1], -lut67[low67]), __dadd_rn(v89, -(double)low67))));
bool k93 = (v89 == (double)low67 && lut_kind67[low67]);
if (k93 && v93 == 0.0) v93 = 0.0;
if (!isfinite(v93) || fabs(v93)>1e12) { *err=68; return; }
trace[67] = v93;
trace_kind[67] = k93;
double v94 = ((v93 > v6) ? 1.0 : 0.0);
bool k94 = true;
if (k94 && v94 == 0.0) v94 = 0.0;
if (!isfinite(v94) || fabs(v94)>1e12) { *err=69; return; }
trace[68] = v94;
trace_kind[68] = k94;
double v95 = state[11];
bool k95 = state_kind[11] != 0;
if (k95 && v95 == 0.0) v95 = 0.0;
if (!isfinite(v95) || fabs(v95)>1e12) { *err=70; return; }
trace[69] = v95;
trace_kind[69] = k95;
double v96 = state[12];
bool k96 = state_kind[12] != 0;
if (k96 && v96 == 0.0) v96 = 0.0;
if (!isfinite(v96) || fabs(v96)>1e12) { *err=71; return; }
trace[70] = v96;
trace_kind[70] = k96;
double v97 = state[13];
bool k97 = state_kind[13] != 0;
if (k97 && v97 == 0.0) v97 = 0.0;
if (!isfinite(v97) || fabs(v97)>1e12) { *err=72; return; }
trace[71] = v97;
trace_kind[71] = k97;
double v98 = __dmul_rn(v17, v18);
bool k98 = k17 && k18;
if (k98 && v98 == 0.0) v98 = 0.0;
if (!isfinite(v98) || fabs(v98)>1e12) { *err=73; return; }
trace[72] = v98;
trace_kind[72] = k98;
double v99 = state[14];
bool k99 = state_kind[14] != 0;
if (k99 && v99 == 0.0) v99 = 0.0;
if (!isfinite(v99) || fabs(v99)>1e12) { *err=74; return; }
trace[73] = v99;
trace_kind[73] = k99;
double v100 = state[15];
bool k100 = state_kind[15] != 0;
if (k100 && v100 == 0.0) v100 = 0.0;
if (!isfinite(v100) || fabs(v100)>1e12) { *err=75; return; }
trace[74] = v100;
trace_kind[74] = k100;
double v101 = state[16];
bool k101 = state_kind[16] != 0;
if (k101 && v101 == 0.0) v101 = 0.0;
if (!isfinite(v101) || fabs(v101)>1e12) { *err=76; return; }
trace[75] = v101;
trace_kind[75] = k101;
double v102 = __dmul_rn(v17, v18);
bool k102 = k17 && k18;
if (k102 && v102 == 0.0) v102 = 0.0;
if (!isfinite(v102) || fabs(v102)>1e12) { *err=77; return; }
trace[76] = v102;
trace_kind[76] = k102;
double v103 = __dmul_rn(v96, v29);
bool k103 = k96 && k29;
if (k103 && v103 == 0.0) v103 = 0.0;
if (!isfinite(v103) || fabs(v103)>1e12) { *err=78; return; }
trace[77] = v103;
trace_kind[77] = k103;
double v104 = __dmul_rn(v97, v90);
bool k104 = k97 && k90;
if (k104 && v104 == 0.0) v104 = 0.0;
if (!isfinite(v104) || fabs(v104)>1e12) { *err=79; return; }
trace[78] = v104;
trace_kind[78] = k104;
double v105 = __dadd_rn(__dmul_rn(v96, v15), v90);
bool k105 = k96 && k15 && k90;
if (k105 && v105 == 0.0) v105 = 0.0;
if (!isfinite(v105) || fabs(v105)>1e12) { *err=80; return; }
trace[79] = v105;
trace_kind[79] = k105;
double v106 = __dadd_rn(__dmul_rn(v97, v15), v29);
bool k106 = k97 && k15 && k29;
if (k106 && v106 == 0.0) v106 = 0.0;
if (!isfinite(v106) || fabs(v106)>1e12) { *err=81; return; }
trace[80] = v106;
trace_kind[80] = k106;
double v107 = __dmul_rn(v100, v31);
bool k107 = k100 && k31;
if (k107 && v107 == 0.0) v107 = 0.0;
if (!isfinite(v107) || fabs(v107)>1e12) { *err=82; return; }
trace[81] = v107;
trace_kind[81] = k107;
double v108 = __dmul_rn(v101, v91);
bool k108 = k101 && k91;
if (k108 && v108 == 0.0) v108 = 0.0;
if (!isfinite(v108) || fabs(v108)>1e12) { *err=83; return; }
trace[82] = v108;
trace_kind[82] = k108;
double v109 = __dadd_rn(__dmul_rn(v100, v15), v91);
bool k109 = k100 && k15 && k91;
if (k109 && v109 == 0.0) v109 = 0.0;
if (!isfinite(v109) || fabs(v109)>1e12) { *err=84; return; }
trace[83] = v109;
trace_kind[83] = k109;
double v110 = __dadd_rn(__dmul_rn(v101, v15), v31);
bool k110 = k101 && k15 && k31;
if (k110 && v110 == 0.0) v110 = 0.0;
if (!isfinite(v110) || fabs(v110)>1e12) { *err=85; return; }
trace[84] = v110;
trace_kind[84] = k110;
double v111 = __dmul_rn(v103, v14);
bool k111 = k103 && k14;
if (k111 && v111 == 0.0) v111 = 0.0;
if (!isfinite(v111) || fabs(v111)>1e12) { *err=86; return; }
trace[85] = v111;
trace_kind[85] = k111;
double v112 = __dmul_rn(v104, v13);
bool k112 = k104 && k13;
if (k112 && v112 == 0.0) v112 = 0.0;
if (!isfinite(v112) || fabs(v112)>1e12) { *err=87; return; }
trace[86] = v112;
trace_kind[86] = k112;
double v113 = __dmul_rn(v107, v14);
bool k113 = k107 && k14;
if (k113 && v113 == 0.0) v113 = 0.0;
if (!isfinite(v113) || fabs(v113)>1e12) { *err=88; return; }
trace[87] = v113;
trace_kind[87] = k113;
double v114 = __dmul_rn(v108, v13);
bool k114 = k108 && k13;
if (k114 && v114 == 0.0) v114 = 0.0;
if (!isfinite(v114) || fabs(v114)>1e12) { *err=89; return; }
trace[88] = v114;
trace_kind[88] = k114;
double v115 = __dmul_rn(v111, v12);
bool k115 = k111 && k12;
if (k115 && v115 == 0.0) v115 = 0.0;
if (!isfinite(v115) || fabs(v115)>1e12) { *err=90; return; }
trace[89] = v115;
trace_kind[89] = k115;
double v116 = __dmul_rn(v113, v12);
bool k116 = k113 && k12;
if (k116 && v116 == 0.0) v116 = 0.0;
if (!isfinite(v116) || fabs(v116)>1e12) { *err=91; return; }
trace[90] = v116;
trace_kind[90] = k116;
double v117 = __dadd_rn(v112, v115);
bool k117 = k112 && k115;
if (k117 && v117 == 0.0) v117 = 0.0;
if (!isfinite(v117) || fabs(v117)>1e12) { *err=92; return; }
trace[91] = v117;
trace_kind[91] = k117;
double v118 = __dadd_rn(v114, v116);
bool k118 = k114 && k116;
if (k118 && v118 == 0.0) v118 = 0.0;
if (!isfinite(v118) || fabs(v118)>1e12) { *err=93; return; }
trace[92] = v118;
trace_kind[92] = k118;
double v119 = __dadd_rn(__dmul_rn(v95, v16), v117);
bool k119 = k95 && k16 && k117;
if (k119 && v119 == 0.0) v119 = 0.0;
if (!isfinite(v119) || fabs(v119)>1e12) { *err=94; return; }
trace[93] = v119;
trace_kind[93] = k119;
double v120 = __dadd_rn(__dmul_rn(v99, v16), v118);
bool k120 = k99 && k16 && k118;
if (k120 && v120 == 0.0) v120 = 0.0;
if (!isfinite(v120) || fabs(v120)>1e12) { *err=95; return; }
trace[94] = v120;
trace_kind[94] = k120;
double v121 = __dmul_rn(v119, v98);
bool k121 = k119 && k98;
if (k121 && v121 == 0.0) v121 = 0.0;
if (!isfinite(v121) || fabs(v121)>1e12) { *err=96; return; }
trace[95] = v121;
trace_kind[95] = k121;
double v122 = __dmul_rn(v120, v102);
bool k122 = k120 && k102;
if (k122 && v122 == 0.0) v122 = 0.0;
if (!isfinite(v122) || fabs(v122)>1e12) { *err=97; return; }
trace[96] = v122;
trace_kind[96] = k122;
double v123 = __dadd_rn(v30, v121);
bool k123 = k30 && k121;
if (k123 && v123 == 0.0) v123 = 0.0;
if (!isfinite(v123) || fabs(v123)>1e12) { *err=98; return; }
trace[97] = v123;
trace_kind[97] = k123;
double v124 = __dadd_rn(v32, v122);
bool k124 = k32 && k122;
if (k124 && v124 == 0.0) v124 = 0.0;
if (!isfinite(v124) || fabs(v124)>1e12) { *err=99; return; }
trace[98] = v124;
trace_kind[98] = k124;
double v125 = ((v123 < v19) ? 1.0 : 0.0);
bool k125 = true;
if (k125 && v125 == 0.0) v125 = 0.0;
if (!isfinite(v125) || fabs(v125)>1e12) { *err=100; return; }
trace[99] = v125;
trace_kind[99] = k125;
double v126 = ((v124 < v19) ? 1.0 : 0.0);
bool k126 = true;
if (k126 && v126 == 0.0) v126 = 0.0;
if (!isfinite(v126) || fabs(v126)>1e12) { *err=101; return; }
trace[100] = v126;
trace_kind[100] = k126;
double v127 = (v125 != 0.0 ? v19 : v123);
bool k127 = (v125 != 0.0 ? k19 : k123);
if (k127 && v127 == 0.0) v127 = 0.0;
if (!isfinite(v127) || fabs(v127)>1e12) { *err=102; return; }
trace[101] = v127;
trace_kind[101] = k127;
double v128 = (v126 != 0.0 ? v19 : v124);
bool k128 = (v126 != 0.0 ? k19 : k124);
if (k128 && v128 == 0.0) v128 = 0.0;
if (!isfinite(v128) || fabs(v128)>1e12) { *err=103; return; }
trace[102] = v128;
trace_kind[102] = k128;
double v129 = ((v127 > v20) ? 1.0 : 0.0);
bool k129 = true;
if (k129 && v129 == 0.0) v129 = 0.0;
if (!isfinite(v129) || fabs(v129)>1e12) { *err=104; return; }
trace[103] = v129;
trace_kind[103] = k129;
double v130 = ((v128 > v20) ? 1.0 : 0.0);
bool k130 = true;
if (k130 && v130 == 0.0) v130 = 0.0;
if (!isfinite(v130) || fabs(v130)>1e12) { *err=105; return; }
trace[104] = v130;
trace_kind[104] = k130;
double v131 = (v129 != 0.0 ? v20 : v127);
bool k131 = (v129 != 0.0 ? k20 : k127);
if (k131 && v131 == 0.0) v131 = 0.0;
if (!isfinite(v131) || fabs(v131)>1e12) { *err=106; return; }
trace[105] = v131;
trace_kind[105] = k131;
double v132 = (v130 != 0.0 ? v20 : v128);
bool k132 = (v130 != 0.0 ? k20 : k128);
if (k132 && v132 == 0.0) v132 = 0.0;
if (!isfinite(v132) || fabs(v132)>1e12) { *err=107; return; }
trace[106] = v132;
trace_kind[106] = k132;
double v133 = v93;
bool k133 = k93;
if (k133 && v133 == 0.0) v133 = 0.0;
if (!isfinite(v133) || fabs(v133)>1e12) { *err=108; return; }
trace[107] = v133;
trace_kind[107] = k133;
double v134 = __dadd_rn(v30, v32);
bool k134 = k30 && k32;
if (k134 && v134 == 0.0) v134 = 0.0;
if (!isfinite(v134) || fabs(v134)>1e12) { *err=109; return; }
trace[108] = v134;
trace_kind[108] = k134;
double v135 = (double)tick;
bool k135 = true;
if (k135 && v135 == 0.0) v135 = 0.0;
if (!isfinite(v135) || fabs(v135)>1e12) { *err=110; return; }
trace[109] = v135;
trace_kind[109] = k135;
state[0] = v27;
state_kind[0] = k27;
state[1] = v131;
state_kind[1] = k131;
state[2] = v28;
state_kind[2] = k28;
state[3] = v132;
state_kind[3] = k132;
state[4] = v90;
state_kind[4] = k90;
state[5] = v91;
state_kind[5] = k91;
state[6] = v90;
state_kind[6] = k90;
state[7] = v91;
state_kind[7] = k91;
state[8] = v92;
state_kind[8] = k92;
state[9] = v92;
state_kind[9] = k92;
state[10] = v92;
state_kind[10] = k92;
state[11] = v119;
state_kind[11] = k119;
state[12] = v105;
state_kind[12] = k105;
state[13] = v106;
state_kind[13] = k106;
state[14] = v120;
state_kind[14] = k120;
state[15] = v109;
state_kind[15] = k109;
state[16] = v110;
state_kind[16] = k110;
}
