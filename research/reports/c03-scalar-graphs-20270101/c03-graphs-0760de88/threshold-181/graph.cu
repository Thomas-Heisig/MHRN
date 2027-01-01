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
double v26 = in[26];
bool k26 = in_kind[26] != 0;
double v27 = in[27];
bool k27 = in_kind[27] != 0;
double v28 = in[28];
bool k28 = in_kind[28] != 0;
double v29 = in[29];
bool k29 = in_kind[29] != 0;
double v30 = in[30];
bool k30 = in_kind[30] != 0;
double v31 = in[31];
bool k31 = in_kind[31] != 0;
if (!k0 || v0<0.0 || v0>=2.0 || floor(v0)!=v0) { *err=1; return; }
if (!k1 || v1<0.0 || v1>=2.0 || floor(v1)!=v1) { *err=1; return; }
if (!k2 || v2<0.0 || v2>=2.0 || floor(v2)!=v2) { *err=1; return; }
if (!k3 || v3<0.0 || v3>=2.0 || floor(v3)!=v3) { *err=1; return; }
double v32 = (v0 * 1.0) + (v1 * 2.0) + (v2 * 4.0) + (v3 * 8.0);
bool k32 = true;
if (k32 && v32 == 0.0) v32 = 0.0;
if (!isfinite(v32) || fabs(v32)>1e12) { *err=1; return; }
trace[0] = v32;
trace_kind[0] = k32;
double v33 = v0;
bool k33 = k0;
if (k33 && v33 == 0.0) v33 = 0.0;
if (!isfinite(v33) || fabs(v33)>1e12) { *err=2; return; }
trace[1] = v33;
trace_kind[1] = k33;
double v34 = v1;
bool k34 = k1;
if (k34 && v34 == 0.0) v34 = 0.0;
if (!isfinite(v34) || fabs(v34)>1e12) { *err=3; return; }
trace[2] = v34;
trace_kind[2] = k34;
double v35 = state[0];
bool k35 = state_kind[0] != 0;
if (k35 && v35 == 0.0) v35 = 0.0;
if (!isfinite(v35) || fabs(v35)>1e12) { *err=4; return; }
trace[3] = v35;
trace_kind[3] = k35;
double v36 = state[1];
bool k36 = state_kind[1] != 0;
if (k36 && v36 == 0.0) v36 = 0.0;
if (!isfinite(v36) || fabs(v36)>1e12) { *err=5; return; }
trace[4] = v36;
trace_kind[4] = k36;
double v37 = state[2];
bool k37 = state_kind[2] != 0;
if (k37 && v37 == 0.0) v37 = 0.0;
if (!isfinite(v37) || fabs(v37)>1e12) { *err=6; return; }
trace[5] = v37;
trace_kind[5] = k37;
double v38 = state[3];
bool k38 = state_kind[3] != 0;
if (k38 && v38 == 0.0) v38 = 0.0;
if (!isfinite(v38) || fabs(v38)>1e12) { *err=7; return; }
trace[6] = v38;
trace_kind[6] = k38;
double v39 = state[4];
bool k39 = state_kind[4] != 0;
if (k39 && v39 == 0.0) v39 = 0.0;
if (!isfinite(v39) || fabs(v39)>1e12) { *err=8; return; }
trace[7] = v39;
trace_kind[7] = k39;
double v40 = state[5];
bool k40 = state_kind[5] != 0;
if (k40 && v40 == 0.0) v40 = 0.0;
if (!isfinite(v40) || fabs(v40)>1e12) { *err=9; return; }
trace[8] = v40;
trace_kind[8] = k40;
double v41 = state[6];
bool k41 = state_kind[6] != 0;
if (k41 && v41 == 0.0) v41 = 0.0;
if (!isfinite(v41) || fabs(v41)>1e12) { *err=10; return; }
trace[9] = v41;
trace_kind[9] = k41;
double v42 = state[7];
bool k42 = state_kind[7] != 0;
if (k42 && v42 == 0.0) v42 = 0.0;
if (!isfinite(v42) || fabs(v42)>1e12) { *err=11; return; }
trace[10] = v42;
trace_kind[10] = k42;
double v43 = state[8];
bool k43 = state_kind[8] != 0;
if (k43 && v43 == 0.0) v43 = 0.0;
if (!isfinite(v43) || fabs(v43)>1e12) { *err=12; return; }
trace[11] = v43;
trace_kind[11] = k43;
double v44 = state[9];
bool k44 = state_kind[9] != 0;
if (k44 && v44 == 0.0) v44 = 0.0;
if (!isfinite(v44) || fabs(v44)>1e12) { *err=13; return; }
trace[12] = v44;
trace_kind[12] = k44;
double v45 = state[10];
bool k45 = state_kind[10] != 0;
if (k45 && v45 == 0.0) v45 = 0.0;
if (!isfinite(v45) || fabs(v45)>1e12) { *err=14; return; }
trace[13] = v45;
trace_kind[13] = k45;
double v46 = state[11];
bool k46 = state_kind[11] != 0;
if (k46 && v46 == 0.0) v46 = 0.0;
if (!isfinite(v46) || fabs(v46)>1e12) { *err=15; return; }
trace[14] = v46;
trace_kind[14] = k46;
double v47 = state[12];
bool k47 = state_kind[12] != 0;
if (k47 && v47 == 0.0) v47 = 0.0;
if (!isfinite(v47) || fabs(v47)>1e12) { *err=16; return; }
trace[15] = v47;
trace_kind[15] = k47;
double v48 = __dmul_rn(v35, v36);
bool k48 = k35 && k36;
if (k48 && v48 == 0.0) v48 = 0.0;
if (!isfinite(v48) || fabs(v48)>1e12) { *err=17; return; }
trace[16] = v48;
trace_kind[16] = k48;
double v49 = __dmul_rn(v37, v38);
bool k49 = k37 && k38;
if (k49 && v49 == 0.0) v49 = 0.0;
if (!isfinite(v49) || fabs(v49)>1e12) { *err=18; return; }
trace[17] = v49;
trace_kind[17] = k49;
double v50 = __dmul_rn(v39, v7);
bool k50 = k39 && k7;
if (k50 && v50 == 0.0) v50 = 0.0;
if (!isfinite(v50) || fabs(v50)>1e12) { *err=19; return; }
trace[18] = v50;
trace_kind[18] = k50;
double v51 = __dmul_rn(v40, v8);
bool k51 = k40 && k8;
if (k51 && v51 == 0.0) v51 = 0.0;
if (!isfinite(v51) || fabs(v51)>1e12) { *err=20; return; }
trace[19] = v51;
trace_kind[19] = k51;
double v52 = __dmul_rn(v41, v42);
bool k52 = k41 && k42;
if (k52 && v52 == 0.0) v52 = 0.0;
if (!isfinite(v52) || fabs(v52)>1e12) { *err=21; return; }
trace[20] = v52;
trace_kind[20] = k52;
double v53 = __dmul_rn(v43, v44);
bool k53 = k43 && k44;
if (k53 && v53 == 0.0) v53 = 0.0;
if (!isfinite(v53) || fabs(v53)>1e12) { *err=22; return; }
trace[21] = v53;
trace_kind[21] = k53;
double v54 = __dmul_rn(v45, v9);
bool k54 = k45 && k9;
if (k54 && v54 == 0.0) v54 = 0.0;
if (!isfinite(v54) || fabs(v54)>1e12) { *err=23; return; }
trace[22] = v54;
trace_kind[22] = k54;
double v55 = __dmul_rn(v46, v10);
bool k55 = k46 && k10;
if (k55 && v55 == 0.0) v55 = 0.0;
if (!isfinite(v55) || fabs(v55)>1e12) { *err=24; return; }
trace[23] = v55;
trace_kind[23] = k55;
double v56 = __dmul_rn(v47, v11);
bool k56 = k47 && k11;
if (k56 && v56 == 0.0) v56 = 0.0;
if (!isfinite(v56) || fabs(v56)>1e12) { *err=25; return; }
trace[24] = v56;
trace_kind[24] = k56;
double v57 = ((v48 > v5) ? 1.0 : 0.0);
bool k57 = true;
if (k57 && v57 == 0.0) v57 = 0.0;
if (!isfinite(v57) || fabs(v57)>1e12) { *err=26; return; }
trace[25] = v57;
trace_kind[25] = k57;
double v58 = ((v49 > v5) ? 1.0 : 0.0);
bool k58 = true;
if (k58 && v58 == 0.0) v58 = 0.0;
if (!isfinite(v58) || fabs(v58)>1e12) { *err=27; return; }
trace[26] = v58;
trace_kind[26] = k58;
double v59 = ((v50 > v5) ? 1.0 : 0.0);
bool k59 = true;
if (k59 && v59 == 0.0) v59 = 0.0;
if (!isfinite(v59) || fabs(v59)>1e12) { *err=28; return; }
trace[27] = v59;
trace_kind[27] = k59;
double v60 = ((v51 > v5) ? 1.0 : 0.0);
bool k60 = true;
if (k60 && v60 == 0.0) v60 = 0.0;
if (!isfinite(v60) || fabs(v60)>1e12) { *err=29; return; }
trace[28] = v60;
trace_kind[28] = k60;
double v61 = ((v52 > v5) ? 1.0 : 0.0);
bool k61 = true;
if (k61 && v61 == 0.0) v61 = 0.0;
if (!isfinite(v61) || fabs(v61)>1e12) { *err=30; return; }
trace[29] = v61;
trace_kind[29] = k61;
double v62 = ((v53 > v5) ? 1.0 : 0.0);
bool k62 = true;
if (k62 && v62 == 0.0) v62 = 0.0;
if (!isfinite(v62) || fabs(v62)>1e12) { *err=31; return; }
trace[30] = v62;
trace_kind[30] = k62;
double v63 = ((v54 < v5) ? 1.0 : 0.0);
bool k63 = true;
if (k63 && v63 == 0.0) v63 = 0.0;
if (!isfinite(v63) || fabs(v63)>1e12) { *err=32; return; }
trace[31] = v63;
trace_kind[31] = k63;
double v64 = ((v55 < v5) ? 1.0 : 0.0);
bool k64 = true;
if (k64 && v64 == 0.0) v64 = 0.0;
if (!isfinite(v64) || fabs(v64)>1e12) { *err=33; return; }
trace[32] = v64;
trace_kind[32] = k64;
double v65 = ((v56 < v5) ? 1.0 : 0.0);
bool k65 = true;
if (k65 && v65 == 0.0) v65 = 0.0;
if (!isfinite(v65) || fabs(v65)>1e12) { *err=34; return; }
trace[33] = v65;
trace_kind[33] = k65;
if (!k57 || v57<0.0 || v57>=2.0 || floor(v57)!=v57) { *err=35; return; }
if (!k64 || v64<0.0 || v64>=2.0 || floor(v64)!=v64) { *err=35; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=35; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=35; return; }
double v66 = (v57 * 1.0) + (v64 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k66 = true;
if (k66 && v66 == 0.0) v66 = 0.0;
if (!isfinite(v66) || fabs(v66)>1e12) { *err=35; return; }
trace[34] = v66;
trace_kind[34] = k66;
double v67 = __dadd_rn(v48, v55);
bool k67 = k48 && k55;
if (k67 && v67 == 0.0) v67 = 0.0;
if (!isfinite(v67) || fabs(v67)>1e12) { *err=36; return; }
trace[35] = v67;
trace_kind[35] = k67;
if (!k58 || v58<0.0 || v58>=2.0 || floor(v58)!=v58) { *err=37; return; }
if (!k65 || v65<0.0 || v65>=2.0 || floor(v65)!=v65) { *err=37; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=37; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=37; return; }
double v68 = (v58 * 1.0) + (v65 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k68 = true;
if (k68 && v68 == 0.0) v68 = 0.0;
if (!isfinite(v68) || fabs(v68)>1e12) { *err=37; return; }
trace[36] = v68;
trace_kind[36] = k68;
double v69 = __dadd_rn(v49, v56);
bool k69 = k49 && k56;
if (k69 && v69 == 0.0) v69 = 0.0;
if (!isfinite(v69) || fabs(v69)>1e12) { *err=38; return; }
trace[37] = v69;
trace_kind[37] = k69;
if (!k59 || v59<0.0 || v59>=2.0 || floor(v59)!=v59) { *err=39; return; }
if (!k60 || v60<0.0 || v60>=2.0 || floor(v60)!=v60) { *err=39; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=39; return; }
if (!k5 || v5<0.0 || v5>=2.0 || floor(v5)!=v5) { *err=39; return; }
double v70 = (v59 * 1.0) + (v60 * 2.0) + (v4 * 4.0) + (v5 * 8.0);
bool k70 = true;
if (k70 && v70 == 0.0) v70 = 0.0;
if (!isfinite(v70) || fabs(v70)>1e12) { *err=39; return; }
trace[38] = v70;
trace_kind[38] = k70;
double v71 = __dadd_rn(v50, v51);
bool k71 = k50 && k51;
if (k71 && v71 == 0.0) v71 = 0.0;
if (!isfinite(v71) || fabs(v71)>1e12) { *err=40; return; }
trace[39] = v71;
trace_kind[39] = k71;
if (!k61 || v61<0.0 || v61>=2.0 || floor(v61)!=v61) { *err=41; return; }
if (!k62 || v62<0.0 || v62>=2.0 || floor(v62)!=v62) { *err=41; return; }
if (!k63 || v63<0.0 || v63>=2.0 || floor(v63)!=v63) { *err=41; return; }
if (!k4 || v4<0.0 || v4>=2.0 || floor(v4)!=v4) { *err=41; return; }
double v72 = (v61 * 1.0) + (v62 * 2.0) + (v63 * 4.0) + (v4 * 8.0);
bool k72 = true;
if (k72 && v72 == 0.0) v72 = 0.0;
if (!isfinite(v72) || fabs(v72)>1e12) { *err=41; return; }
trace[40] = v72;
trace_kind[40] = k72;
double v73 = __dadd_rn(v52, v53);
bool k73 = k52 && k53;
if (k73 && v73 == 0.0) v73 = 0.0;
if (!isfinite(v73) || fabs(v73)>1e12) { *err=42; return; }
trace[41] = v73;
trace_kind[41] = k73;
double v74 = __dmul_rn(v24, v12);
bool k74 = k24 && k12;
if (k74 && v74 == 0.0) v74 = 0.0;
if (!isfinite(v74) || fabs(v74)>1e12) { *err=43; return; }
trace[42] = v74;
trace_kind[42] = k74;
double v75 = __dadd_rn(__dmul_rn(v67, v22), v23);
bool k75 = k67 && k22 && k23;
if (k75 && v75 == 0.0) v75 = 0.0;
if (!isfinite(v75) || fabs(v75)>1e12) { *err=44; return; }
trace[43] = v75;
trace_kind[43] = k75;
double v76 = __dadd_rn(__dmul_rn(v69, v22), v23);
bool k76 = k69 && k22 && k23;
if (k76 && v76 == 0.0) v76 = 0.0;
if (!isfinite(v76) || fabs(v76)>1e12) { *err=45; return; }
trace[44] = v76;
trace_kind[44] = k76;
double v77 = __dadd_rn(__dmul_rn(v71, v22), v23);
bool k77 = k71 && k22 && k23;
if (k77 && v77 == 0.0) v77 = 0.0;
if (!isfinite(v77) || fabs(v77)>1e12) { *err=46; return; }
trace[45] = v77;
trace_kind[45] = k77;
double v78 = __dadd_rn(v73, v54);
bool k78 = k73 && k54;
if (k78 && v78 == 0.0) v78 = 0.0;
if (!isfinite(v78) || fabs(v78)>1e12) { *err=47; return; }
trace[46] = v78;
trace_kind[46] = k78;
double v79 = __dadd_rn(v25, v74);
bool k79 = k25 && k74;
if (k79 && v79 == 0.0) v79 = 0.0;
if (!isfinite(v79) || fabs(v79)>1e12) { *err=48; return; }
trace[47] = v79;
trace_kind[47] = k79;
double v80 = ((v75 < v5) ? 1.0 : 0.0);
bool k80 = true;
if (k80 && v80 == 0.0) v80 = 0.0;
if (!isfinite(v80) || fabs(v80)>1e12) { *err=49; return; }
trace[48] = v80;
trace_kind[48] = k80;
double v81 = ((v76 < v5) ? 1.0 : 0.0);
bool k81 = true;
if (k81 && v81 == 0.0) v81 = 0.0;
if (!isfinite(v81) || fabs(v81)>1e12) { *err=50; return; }
trace[49] = v81;
trace_kind[49] = k81;
double v82 = ((v77 < v5) ? 1.0 : 0.0);
bool k82 = true;
if (k82 && v82 == 0.0) v82 = 0.0;
if (!isfinite(v82) || fabs(v82)>1e12) { *err=51; return; }
trace[50] = v82;
trace_kind[50] = k82;
double v83 = __dadd_rn(__dmul_rn(v78, v22), v23);
bool k83 = k78 && k22 && k23;
if (k83 && v83 == 0.0) v83 = 0.0;
if (!isfinite(v83) || fabs(v83)>1e12) { *err=52; return; }
trace[51] = v83;
trace_kind[51] = k83;
double v84 = __dadd_rn(__dmul_rn(v79, v26), v6);
bool k84 = k79 && k26 && k6;
if (k84 && v84 == 0.0) v84 = 0.0;
if (!isfinite(v84) || fabs(v84)>1e12) { *err=53; return; }
trace[52] = v84;
trace_kind[52] = k84;
double v85 = (v80 != 0.0 ? v5 : v75);
bool k85 = (v80 != 0.0 ? k5 : k75);
if (k85 && v85 == 0.0) v85 = 0.0;
if (!isfinite(v85) || fabs(v85)>1e12) { *err=54; return; }
trace[53] = v85;
trace_kind[53] = k85;
double v86 = (v81 != 0.0 ? v5 : v76);
bool k86 = (v81 != 0.0 ? k5 : k76);
if (k86 && v86 == 0.0) v86 = 0.0;
if (!isfinite(v86) || fabs(v86)>1e12) { *err=55; return; }
trace[54] = v86;
trace_kind[54] = k86;
double v87 = (v82 != 0.0 ? v5 : v77);
bool k87 = (v82 != 0.0 ? k5 : k77);
if (k87 && v87 == 0.0) v87 = 0.0;
if (!isfinite(v87) || fabs(v87)>1e12) { *err=56; return; }
trace[55] = v87;
trace_kind[55] = k87;
double v88 = ((v83 < v5) ? 1.0 : 0.0);
bool k88 = true;
if (k88 && v88 == 0.0) v88 = 0.0;
if (!isfinite(v88) || fabs(v88)>1e12) { *err=57; return; }
trace[56] = v88;
trace_kind[56] = k88;
double v89 = ((v84 < v27) ? 1.0 : 0.0);
bool k89 = true;
if (k89 && v89 == 0.0) v89 = 0.0;
if (!isfinite(v89) || fabs(v89)>1e12) { *err=58; return; }
trace[57] = v89;
trace_kind[57] = k89;
double v90 = ((v85 > v21) ? 1.0 : 0.0);
bool k90 = true;
if (k90 && v90 == 0.0) v90 = 0.0;
if (!isfinite(v90) || fabs(v90)>1e12) { *err=59; return; }
trace[58] = v90;
trace_kind[58] = k90;
double v91 = ((v86 > v21) ? 1.0 : 0.0);
bool k91 = true;
if (k91 && v91 == 0.0) v91 = 0.0;
if (!isfinite(v91) || fabs(v91)>1e12) { *err=60; return; }
trace[59] = v91;
trace_kind[59] = k91;
double v92 = ((v87 > v21) ? 1.0 : 0.0);
bool k92 = true;
if (k92 && v92 == 0.0) v92 = 0.0;
if (!isfinite(v92) || fabs(v92)>1e12) { *err=61; return; }
trace[60] = v92;
trace_kind[60] = k92;
double v93 = (v88 != 0.0 ? v5 : v83);
bool k93 = (v88 != 0.0 ? k5 : k83);
if (k93 && v93 == 0.0) v93 = 0.0;
if (!isfinite(v93) || fabs(v93)>1e12) { *err=62; return; }
trace[61] = v93;
trace_kind[61] = k93;
double v94 = (v89 != 0.0 ? v27 : v84);
bool k94 = (v89 != 0.0 ? k27 : k84);
if (k94 && v94 == 0.0) v94 = 0.0;
if (!isfinite(v94) || fabs(v94)>1e12) { *err=63; return; }
trace[62] = v94;
trace_kind[62] = k94;
double v95 = (v90 != 0.0 ? v21 : v85);
bool k95 = (v90 != 0.0 ? k21 : k85);
if (k95 && v95 == 0.0) v95 = 0.0;
if (!isfinite(v95) || fabs(v95)>1e12) { *err=64; return; }
trace[63] = v95;
trace_kind[63] = k95;
double v96 = (v91 != 0.0 ? v21 : v86);
bool k96 = (v91 != 0.0 ? k21 : k86);
if (k96 && v96 == 0.0) v96 = 0.0;
if (!isfinite(v96) || fabs(v96)>1e12) { *err=65; return; }
trace[64] = v96;
trace_kind[64] = k96;
double v97 = (v92 != 0.0 ? v21 : v87);
bool k97 = (v92 != 0.0 ? k21 : k87);
if (k97 && v97 == 0.0) v97 = 0.0;
if (!isfinite(v97) || fabs(v97)>1e12) { *err=66; return; }
trace[65] = v97;
trace_kind[65] = k97;
double v98 = ((v93 > v21) ? 1.0 : 0.0);
bool k98 = true;
if (k98 && v98 == 0.0) v98 = 0.0;
if (!isfinite(v98) || fabs(v98)>1e12) { *err=67; return; }
trace[66] = v98;
trace_kind[66] = k98;
double v99 = ((v94 > v28) ? 1.0 : 0.0);
bool k99 = true;
if (k99 && v99 == 0.0) v99 = 0.0;
if (!isfinite(v99) || fabs(v99)>1e12) { *err=68; return; }
trace[67] = v99;
trace_kind[67] = k99;
const double lut68[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind68[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v95<0.0 || v95>15.0) { *err=69; return; }
int low68 = (int)floor(v95);
double v100 = (v95 == (double)low68 ? lut68[low68] : __dadd_rn(lut68[low68], __dmul_rn(__dadd_rn(lut68[low68+1], -lut68[low68]), __dadd_rn(v95, -(double)low68))));
bool k100 = (v95 == (double)low68 && lut_kind68[low68]);
if (k100 && v100 == 0.0) v100 = 0.0;
if (!isfinite(v100) || fabs(v100)>1e12) { *err=69; return; }
trace[68] = v100;
trace_kind[68] = k100;
const double lut69[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind69[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v96<0.0 || v96>15.0) { *err=70; return; }
int low69 = (int)floor(v96);
double v101 = (v96 == (double)low69 ? lut69[low69] : __dadd_rn(lut69[low69], __dmul_rn(__dadd_rn(lut69[low69+1], -lut69[low69]), __dadd_rn(v96, -(double)low69))));
bool k101 = (v96 == (double)low69 && lut_kind69[low69]);
if (k101 && v101 == 0.0) v101 = 0.0;
if (!isfinite(v101) || fabs(v101)>1e12) { *err=70; return; }
trace[69] = v101;
trace_kind[69] = k101;
const double lut70[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind70[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v97<0.0 || v97>15.0) { *err=71; return; }
int low70 = (int)floor(v97);
double v102 = (v97 == (double)low70 ? lut70[low70] : __dadd_rn(lut70[low70], __dmul_rn(__dadd_rn(lut70[low70+1], -lut70[low70]), __dadd_rn(v97, -(double)low70))));
bool k102 = (v97 == (double)low70 && lut_kind70[low70]);
if (k102 && v102 == 0.0) v102 = 0.0;
if (!isfinite(v102) || fabs(v102)>1e12) { *err=71; return; }
trace[70] = v102;
trace_kind[70] = k102;
double v103 = (v98 != 0.0 ? v21 : v93);
bool k103 = (v98 != 0.0 ? k21 : k93);
if (k103 && v103 == 0.0) v103 = 0.0;
if (!isfinite(v103) || fabs(v103)>1e12) { *err=72; return; }
trace[71] = v103;
trace_kind[71] = k103;
double v104 = (v99 != 0.0 ? v28 : v94);
bool k104 = (v99 != 0.0 ? k28 : k94);
if (k104 && v104 == 0.0) v104 = 0.0;
if (!isfinite(v104) || fabs(v104)>1e12) { *err=73; return; }
trace[72] = v104;
trace_kind[72] = k104;
double v105 = ((v100 > v104) ? 1.0 : 0.0);
bool k105 = true;
if (k105 && v105 == 0.0) v105 = 0.0;
if (!isfinite(v105) || fabs(v105)>1e12) { *err=74; return; }
trace[73] = v105;
trace_kind[73] = k105;
double v106 = ((v101 > v104) ? 1.0 : 0.0);
bool k106 = true;
if (k106 && v106 == 0.0) v106 = 0.0;
if (!isfinite(v106) || fabs(v106)>1e12) { *err=75; return; }
trace[74] = v106;
trace_kind[74] = k106;
double v107 = ((v102 > v104) ? 1.0 : 0.0);
bool k107 = true;
if (k107 && v107 == 0.0) v107 = 0.0;
if (!isfinite(v107) || fabs(v107)>1e12) { *err=76; return; }
trace[75] = v107;
trace_kind[75] = k107;
const double lut76[] = {0x0.0p+0, 0x1.1000000000000p+4, 0x1.1000000000000p+5, 0x1.9800000000000p+5, 0x1.1000000000000p+6, 0x1.5400000000000p+6, 0x1.9800000000000p+6, 0x1.dc00000000000p+6, 0x1.1000000000000p+7, 0x1.3200000000000p+7, 0x1.5400000000000p+7, 0x1.7600000000000p+7, 0x1.9800000000000p+7, 0x1.ba00000000000p+7, 0x1.dc00000000000p+7, 0x1.fe00000000000p+7};
const bool lut_kind76[] = {true, true, true, true, true, true, true, true, true, true, true, true, true, true, true, true};
if (v103<0.0 || v103>15.0) { *err=77; return; }
int low76 = (int)floor(v103);
double v108 = (v103 == (double)low76 ? lut76[low76] : __dadd_rn(lut76[low76], __dmul_rn(__dadd_rn(lut76[low76+1], -lut76[low76]), __dadd_rn(v103, -(double)low76))));
bool k108 = (v103 == (double)low76 && lut_kind76[low76]);
if (k108 && v108 == 0.0) v108 = 0.0;
if (!isfinite(v108) || fabs(v108)>1e12) { *err=77; return; }
trace[76] = v108;
trace_kind[76] = k108;
double v109 = __dmul_rn(v104, v12);
bool k109 = k104 && k12;
if (k109 && v109 == 0.0) v109 = 0.0;
if (!isfinite(v109) || fabs(v109)>1e12) { *err=78; return; }
trace[77] = v109;
trace_kind[77] = k109;
double v110 = __dadd_rn(v100, v109);
bool k110 = k100 && k109;
if (k110 && v110 == 0.0) v110 = 0.0;
if (!isfinite(v110) || fabs(v110)>1e12) { *err=79; return; }
trace[78] = v110;
trace_kind[78] = k110;
double v111 = __dadd_rn(v101, v109);
bool k111 = k101 && k109;
if (k111 && v111 == 0.0) v111 = 0.0;
if (!isfinite(v111) || fabs(v111)>1e12) { *err=80; return; }
trace[79] = v111;
trace_kind[79] = k111;
double v112 = __dadd_rn(v102, v109);
bool k112 = k102 && k109;
if (k112 && v112 == 0.0) v112 = 0.0;
if (!isfinite(v112) || fabs(v112)>1e12) { *err=81; return; }
trace[80] = v112;
trace_kind[80] = k112;
double v113 = __dadd_rn(v108, v109);
bool k113 = k108 && k109;
if (k113 && v113 == 0.0) v113 = 0.0;
if (!isfinite(v113) || fabs(v113)>1e12) { *err=82; return; }
trace[81] = v113;
trace_kind[81] = k113;
double v114 = ((v108 > v104) ? 1.0 : 0.0);
bool k114 = true;
if (k114 && v114 == 0.0) v114 = 0.0;
if (!isfinite(v114) || fabs(v114)>1e12) { *err=83; return; }
trace[82] = v114;
trace_kind[82] = k114;
double v115 = __dadd_rn(__dmul_rn(v110, v31), v29);
bool k115 = k110 && k31 && k29;
if (k115 && v115 == 0.0) v115 = 0.0;
if (!isfinite(v115) || fabs(v115)>1e12) { *err=84; return; }
trace[83] = v115;
trace_kind[83] = k115;
double v116 = __dadd_rn(__dmul_rn(v111, v31), v29);
bool k116 = k111 && k31 && k29;
if (k116 && v116 == 0.0) v116 = 0.0;
if (!isfinite(v116) || fabs(v116)>1e12) { *err=85; return; }
trace[84] = v116;
trace_kind[84] = k116;
double v117 = __dadd_rn(__dmul_rn(v112, v31), v29);
bool k117 = k112 && k31 && k29;
if (k117 && v117 == 0.0) v117 = 0.0;
if (!isfinite(v117) || fabs(v117)>1e12) { *err=86; return; }
trace[85] = v117;
trace_kind[85] = k117;
double v118 = __dadd_rn(__dmul_rn(v113, v31), v29);
bool k118 = k113 && k31 && k29;
if (k118 && v118 == 0.0) v118 = 0.0;
if (!isfinite(v118) || fabs(v118)>1e12) { *err=87; return; }
trace[86] = v118;
trace_kind[86] = k118;
double v119 = ((v115 < v5) ? 1.0 : 0.0);
bool k119 = true;
if (k119 && v119 == 0.0) v119 = 0.0;
if (!isfinite(v119) || fabs(v119)>1e12) { *err=88; return; }
trace[87] = v119;
trace_kind[87] = k119;
double v120 = ((v116 < v5) ? 1.0 : 0.0);
bool k120 = true;
if (k120 && v120 == 0.0) v120 = 0.0;
if (!isfinite(v120) || fabs(v120)>1e12) { *err=89; return; }
trace[88] = v120;
trace_kind[88] = k120;
double v121 = ((v117 < v5) ? 1.0 : 0.0);
bool k121 = true;
if (k121 && v121 == 0.0) v121 = 0.0;
if (!isfinite(v121) || fabs(v121)>1e12) { *err=90; return; }
trace[89] = v121;
trace_kind[89] = k121;
double v122 = ((v118 < v5) ? 1.0 : 0.0);
bool k122 = true;
if (k122 && v122 == 0.0) v122 = 0.0;
if (!isfinite(v122) || fabs(v122)>1e12) { *err=91; return; }
trace[90] = v122;
trace_kind[90] = k122;
double v123 = (v119 != 0.0 ? v5 : v115);
bool k123 = (v119 != 0.0 ? k5 : k115);
if (k123 && v123 == 0.0) v123 = 0.0;
if (!isfinite(v123) || fabs(v123)>1e12) { *err=92; return; }
trace[91] = v123;
trace_kind[91] = k123;
double v124 = (v120 != 0.0 ? v5 : v116);
bool k124 = (v120 != 0.0 ? k5 : k116);
if (k124 && v124 == 0.0) v124 = 0.0;
if (!isfinite(v124) || fabs(v124)>1e12) { *err=93; return; }
trace[92] = v124;
trace_kind[92] = k124;
double v125 = (v121 != 0.0 ? v5 : v117);
bool k125 = (v121 != 0.0 ? k5 : k117);
if (k125 && v125 == 0.0) v125 = 0.0;
if (!isfinite(v125) || fabs(v125)>1e12) { *err=94; return; }
trace[93] = v125;
trace_kind[93] = k125;
double v126 = (v122 != 0.0 ? v5 : v118);
bool k126 = (v122 != 0.0 ? k5 : k118);
if (k126 && v126 == 0.0) v126 = 0.0;
if (!isfinite(v126) || fabs(v126)>1e12) { *err=95; return; }
trace[94] = v126;
trace_kind[94] = k126;
double v127 = ((v123 > v30) ? 1.0 : 0.0);
bool k127 = true;
if (k127 && v127 == 0.0) v127 = 0.0;
if (!isfinite(v127) || fabs(v127)>1e12) { *err=96; return; }
trace[95] = v127;
trace_kind[95] = k127;
double v128 = ((v124 > v30) ? 1.0 : 0.0);
bool k128 = true;
if (k128 && v128 == 0.0) v128 = 0.0;
if (!isfinite(v128) || fabs(v128)>1e12) { *err=97; return; }
trace[96] = v128;
trace_kind[96] = k128;
double v129 = ((v125 > v30) ? 1.0 : 0.0);
bool k129 = true;
if (k129 && v129 == 0.0) v129 = 0.0;
if (!isfinite(v129) || fabs(v129)>1e12) { *err=98; return; }
trace[97] = v129;
trace_kind[97] = k129;
double v130 = ((v126 > v30) ? 1.0 : 0.0);
bool k130 = true;
if (k130 && v130 == 0.0) v130 = 0.0;
if (!isfinite(v130) || fabs(v130)>1e12) { *err=99; return; }
trace[98] = v130;
trace_kind[98] = k130;
double v131 = (v127 != 0.0 ? v30 : v123);
bool k131 = (v127 != 0.0 ? k30 : k123);
if (k131 && v131 == 0.0) v131 = 0.0;
if (!isfinite(v131) || fabs(v131)>1e12) { *err=100; return; }
trace[99] = v131;
trace_kind[99] = k131;
double v132 = (v128 != 0.0 ? v30 : v124);
bool k132 = (v128 != 0.0 ? k30 : k124);
if (k132 && v132 == 0.0) v132 = 0.0;
if (!isfinite(v132) || fabs(v132)>1e12) { *err=101; return; }
trace[100] = v132;
trace_kind[100] = k132;
double v133 = (v129 != 0.0 ? v30 : v125);
bool k133 = (v129 != 0.0 ? k30 : k125);
if (k133 && v133 == 0.0) v133 = 0.0;
if (!isfinite(v133) || fabs(v133)>1e12) { *err=102; return; }
trace[101] = v133;
trace_kind[101] = k133;
double v134 = (v130 != 0.0 ? v30 : v126);
bool k134 = (v130 != 0.0 ? k30 : k126);
if (k134 && v134 == 0.0) v134 = 0.0;
if (!isfinite(v134) || fabs(v134)>1e12) { *err=103; return; }
trace[102] = v134;
trace_kind[102] = k134;
double v135 = state[13];
bool k135 = state_kind[13] != 0;
if (k135 && v135 == 0.0) v135 = 0.0;
if (!isfinite(v135) || fabs(v135)>1e12) { *err=104; return; }
trace[103] = v135;
trace_kind[103] = k135;
double v136 = state[14];
bool k136 = state_kind[14] != 0;
if (k136 && v136 == 0.0) v136 = 0.0;
if (!isfinite(v136) || fabs(v136)>1e12) { *err=105; return; }
trace[104] = v136;
trace_kind[104] = k136;
double v137 = state[15];
bool k137 = state_kind[15] != 0;
if (k137 && v137 == 0.0) v137 = 0.0;
if (!isfinite(v137) || fabs(v137)>1e12) { *err=106; return; }
trace[105] = v137;
trace_kind[105] = k137;
double v138 = __dmul_rn(v17, v18);
bool k138 = k17 && k18;
if (k138 && v138 == 0.0) v138 = 0.0;
if (!isfinite(v138) || fabs(v138)>1e12) { *err=107; return; }
trace[106] = v138;
trace_kind[106] = k138;
double v139 = state[16];
bool k139 = state_kind[16] != 0;
if (k139 && v139 == 0.0) v139 = 0.0;
if (!isfinite(v139) || fabs(v139)>1e12) { *err=108; return; }
trace[107] = v139;
trace_kind[107] = k139;
double v140 = state[17];
bool k140 = state_kind[17] != 0;
if (k140 && v140 == 0.0) v140 = 0.0;
if (!isfinite(v140) || fabs(v140)>1e12) { *err=109; return; }
trace[108] = v140;
trace_kind[108] = k140;
double v141 = state[18];
bool k141 = state_kind[18] != 0;
if (k141 && v141 == 0.0) v141 = 0.0;
if (!isfinite(v141) || fabs(v141)>1e12) { *err=110; return; }
trace[109] = v141;
trace_kind[109] = k141;
double v142 = __dmul_rn(v17, v18);
bool k142 = k17 && k18;
if (k142 && v142 == 0.0) v142 = 0.0;
if (!isfinite(v142) || fabs(v142)>1e12) { *err=111; return; }
trace[110] = v142;
trace_kind[110] = k142;
double v143 = state[19];
bool k143 = state_kind[19] != 0;
if (k143 && v143 == 0.0) v143 = 0.0;
if (!isfinite(v143) || fabs(v143)>1e12) { *err=112; return; }
trace[111] = v143;
trace_kind[111] = k143;
double v144 = state[20];
bool k144 = state_kind[20] != 0;
if (k144 && v144 == 0.0) v144 = 0.0;
if (!isfinite(v144) || fabs(v144)>1e12) { *err=113; return; }
trace[112] = v144;
trace_kind[112] = k144;
double v145 = state[21];
bool k145 = state_kind[21] != 0;
if (k145 && v145 == 0.0) v145 = 0.0;
if (!isfinite(v145) || fabs(v145)>1e12) { *err=114; return; }
trace[113] = v145;
trace_kind[113] = k145;
double v146 = __dmul_rn(v17, v18);
bool k146 = k17 && k18;
if (k146 && v146 == 0.0) v146 = 0.0;
if (!isfinite(v146) || fabs(v146)>1e12) { *err=115; return; }
trace[114] = v146;
trace_kind[114] = k146;
double v147 = state[22];
bool k147 = state_kind[22] != 0;
if (k147 && v147 == 0.0) v147 = 0.0;
if (!isfinite(v147) || fabs(v147)>1e12) { *err=116; return; }
trace[115] = v147;
trace_kind[115] = k147;
double v148 = state[23];
bool k148 = state_kind[23] != 0;
if (k148 && v148 == 0.0) v148 = 0.0;
if (!isfinite(v148) || fabs(v148)>1e12) { *err=117; return; }
trace[116] = v148;
trace_kind[116] = k148;
double v149 = state[24];
bool k149 = state_kind[24] != 0;
if (k149 && v149 == 0.0) v149 = 0.0;
if (!isfinite(v149) || fabs(v149)>1e12) { *err=118; return; }
trace[117] = v149;
trace_kind[117] = k149;
double v150 = __dmul_rn(v17, v18);
bool k150 = k17 && k18;
if (k150 && v150 == 0.0) v150 = 0.0;
if (!isfinite(v150) || fabs(v150)>1e12) { *err=119; return; }
trace[118] = v150;
trace_kind[118] = k150;
double v151 = __dmul_rn(v136, v35);
bool k151 = k136 && k35;
if (k151 && v151 == 0.0) v151 = 0.0;
if (!isfinite(v151) || fabs(v151)>1e12) { *err=120; return; }
trace[119] = v151;
trace_kind[119] = k151;
double v152 = __dmul_rn(v137, v105);
bool k152 = k137 && k105;
if (k152 && v152 == 0.0) v152 = 0.0;
if (!isfinite(v152) || fabs(v152)>1e12) { *err=121; return; }
trace[120] = v152;
trace_kind[120] = k152;
double v153 = __dadd_rn(__dmul_rn(v136, v15), v105);
bool k153 = k136 && k15 && k105;
if (k153 && v153 == 0.0) v153 = 0.0;
if (!isfinite(v153) || fabs(v153)>1e12) { *err=122; return; }
trace[121] = v153;
trace_kind[121] = k153;
double v154 = __dadd_rn(__dmul_rn(v137, v15), v35);
bool k154 = k137 && k15 && k35;
if (k154 && v154 == 0.0) v154 = 0.0;
if (!isfinite(v154) || fabs(v154)>1e12) { *err=123; return; }
trace[122] = v154;
trace_kind[122] = k154;
double v155 = __dmul_rn(v140, v37);
bool k155 = k140 && k37;
if (k155 && v155 == 0.0) v155 = 0.0;
if (!isfinite(v155) || fabs(v155)>1e12) { *err=124; return; }
trace[123] = v155;
trace_kind[123] = k155;
double v156 = __dmul_rn(v141, v106);
bool k156 = k141 && k106;
if (k156 && v156 == 0.0) v156 = 0.0;
if (!isfinite(v156) || fabs(v156)>1e12) { *err=125; return; }
trace[124] = v156;
trace_kind[124] = k156;
double v157 = __dadd_rn(__dmul_rn(v140, v15), v106);
bool k157 = k140 && k15 && k106;
if (k157 && v157 == 0.0) v157 = 0.0;
if (!isfinite(v157) || fabs(v157)>1e12) { *err=126; return; }
trace[125] = v157;
trace_kind[125] = k157;
double v158 = __dadd_rn(__dmul_rn(v141, v15), v37);
bool k158 = k141 && k15 && k37;
if (k158 && v158 == 0.0) v158 = 0.0;
if (!isfinite(v158) || fabs(v158)>1e12) { *err=127; return; }
trace[126] = v158;
trace_kind[126] = k158;
double v159 = __dmul_rn(v144, v41);
bool k159 = k144 && k41;
if (k159 && v159 == 0.0) v159 = 0.0;
if (!isfinite(v159) || fabs(v159)>1e12) { *err=128; return; }
trace[127] = v159;
trace_kind[127] = k159;
double v160 = __dmul_rn(v145, v114);
bool k160 = k145 && k114;
if (k160 && v160 == 0.0) v160 = 0.0;
if (!isfinite(v160) || fabs(v160)>1e12) { *err=129; return; }
trace[128] = v160;
trace_kind[128] = k160;
double v161 = __dadd_rn(__dmul_rn(v144, v15), v114);
bool k161 = k144 && k15 && k114;
if (k161 && v161 == 0.0) v161 = 0.0;
if (!isfinite(v161) || fabs(v161)>1e12) { *err=130; return; }
trace[129] = v161;
trace_kind[129] = k161;
double v162 = __dadd_rn(__dmul_rn(v145, v15), v41);
bool k162 = k145 && k15 && k41;
if (k162 && v162 == 0.0) v162 = 0.0;
if (!isfinite(v162) || fabs(v162)>1e12) { *err=131; return; }
trace[130] = v162;
trace_kind[130] = k162;
double v163 = __dmul_rn(v148, v43);
bool k163 = k148 && k43;
if (k163 && v163 == 0.0) v163 = 0.0;
if (!isfinite(v163) || fabs(v163)>1e12) { *err=132; return; }
trace[131] = v163;
trace_kind[131] = k163;
double v164 = __dmul_rn(v149, v114);
bool k164 = k149 && k114;
if (k164 && v164 == 0.0) v164 = 0.0;
if (!isfinite(v164) || fabs(v164)>1e12) { *err=133; return; }
trace[132] = v164;
trace_kind[132] = k164;
double v165 = __dadd_rn(__dmul_rn(v148, v15), v114);
bool k165 = k148 && k15 && k114;
if (k165 && v165 == 0.0) v165 = 0.0;
if (!isfinite(v165) || fabs(v165)>1e12) { *err=134; return; }
trace[133] = v165;
trace_kind[133] = k165;
double v166 = __dadd_rn(__dmul_rn(v149, v15), v43);
bool k166 = k149 && k15 && k43;
if (k166 && v166 == 0.0) v166 = 0.0;
if (!isfinite(v166) || fabs(v166)>1e12) { *err=135; return; }
trace[134] = v166;
trace_kind[134] = k166;
double v167 = __dmul_rn(v151, v14);
bool k167 = k151 && k14;
if (k167 && v167 == 0.0) v167 = 0.0;
if (!isfinite(v167) || fabs(v167)>1e12) { *err=136; return; }
trace[135] = v167;
trace_kind[135] = k167;
double v168 = __dmul_rn(v152, v13);
bool k168 = k152 && k13;
if (k168 && v168 == 0.0) v168 = 0.0;
if (!isfinite(v168) || fabs(v168)>1e12) { *err=137; return; }
trace[136] = v168;
trace_kind[136] = k168;
double v169 = __dmul_rn(v155, v14);
bool k169 = k155 && k14;
if (k169 && v169 == 0.0) v169 = 0.0;
if (!isfinite(v169) || fabs(v169)>1e12) { *err=138; return; }
trace[137] = v169;
trace_kind[137] = k169;
double v170 = __dmul_rn(v156, v13);
bool k170 = k156 && k13;
if (k170 && v170 == 0.0) v170 = 0.0;
if (!isfinite(v170) || fabs(v170)>1e12) { *err=139; return; }
trace[138] = v170;
trace_kind[138] = k170;
double v171 = __dmul_rn(v159, v14);
bool k171 = k159 && k14;
if (k171 && v171 == 0.0) v171 = 0.0;
if (!isfinite(v171) || fabs(v171)>1e12) { *err=140; return; }
trace[139] = v171;
trace_kind[139] = k171;
double v172 = __dmul_rn(v160, v13);
bool k172 = k160 && k13;
if (k172 && v172 == 0.0) v172 = 0.0;
if (!isfinite(v172) || fabs(v172)>1e12) { *err=141; return; }
trace[140] = v172;
trace_kind[140] = k172;
double v173 = __dmul_rn(v163, v14);
bool k173 = k163 && k14;
if (k173 && v173 == 0.0) v173 = 0.0;
if (!isfinite(v173) || fabs(v173)>1e12) { *err=142; return; }
trace[141] = v173;
trace_kind[141] = k173;
double v174 = __dmul_rn(v164, v13);
bool k174 = k164 && k13;
if (k174 && v174 == 0.0) v174 = 0.0;
if (!isfinite(v174) || fabs(v174)>1e12) { *err=143; return; }
trace[142] = v174;
trace_kind[142] = k174;
double v175 = __dmul_rn(v167, v12);
bool k175 = k167 && k12;
if (k175 && v175 == 0.0) v175 = 0.0;
if (!isfinite(v175) || fabs(v175)>1e12) { *err=144; return; }
trace[143] = v175;
trace_kind[143] = k175;
double v176 = __dmul_rn(v169, v12);
bool k176 = k169 && k12;
if (k176 && v176 == 0.0) v176 = 0.0;
if (!isfinite(v176) || fabs(v176)>1e12) { *err=145; return; }
trace[144] = v176;
trace_kind[144] = k176;
double v177 = __dmul_rn(v171, v12);
bool k177 = k171 && k12;
if (k177 && v177 == 0.0) v177 = 0.0;
if (!isfinite(v177) || fabs(v177)>1e12) { *err=146; return; }
trace[145] = v177;
trace_kind[145] = k177;
double v178 = __dmul_rn(v173, v12);
bool k178 = k173 && k12;
if (k178 && v178 == 0.0) v178 = 0.0;
if (!isfinite(v178) || fabs(v178)>1e12) { *err=147; return; }
trace[146] = v178;
trace_kind[146] = k178;
double v179 = __dadd_rn(v168, v175);
bool k179 = k168 && k175;
if (k179 && v179 == 0.0) v179 = 0.0;
if (!isfinite(v179) || fabs(v179)>1e12) { *err=148; return; }
trace[147] = v179;
trace_kind[147] = k179;
double v180 = __dadd_rn(v170, v176);
bool k180 = k170 && k176;
if (k180 && v180 == 0.0) v180 = 0.0;
if (!isfinite(v180) || fabs(v180)>1e12) { *err=149; return; }
trace[148] = v180;
trace_kind[148] = k180;
double v181 = __dadd_rn(v172, v177);
bool k181 = k172 && k177;
if (k181 && v181 == 0.0) v181 = 0.0;
if (!isfinite(v181) || fabs(v181)>1e12) { *err=150; return; }
trace[149] = v181;
trace_kind[149] = k181;
double v182 = __dadd_rn(v174, v178);
bool k182 = k174 && k178;
if (k182 && v182 == 0.0) v182 = 0.0;
if (!isfinite(v182) || fabs(v182)>1e12) { *err=151; return; }
trace[150] = v182;
trace_kind[150] = k182;
double v183 = __dadd_rn(__dmul_rn(v135, v16), v179);
bool k183 = k135 && k16 && k179;
if (k183 && v183 == 0.0) v183 = 0.0;
if (!isfinite(v183) || fabs(v183)>1e12) { *err=152; return; }
trace[151] = v183;
trace_kind[151] = k183;
double v184 = __dadd_rn(__dmul_rn(v139, v16), v180);
bool k184 = k139 && k16 && k180;
if (k184 && v184 == 0.0) v184 = 0.0;
if (!isfinite(v184) || fabs(v184)>1e12) { *err=153; return; }
trace[152] = v184;
trace_kind[152] = k184;
double v185 = __dadd_rn(__dmul_rn(v143, v16), v181);
bool k185 = k143 && k16 && k181;
if (k185 && v185 == 0.0) v185 = 0.0;
if (!isfinite(v185) || fabs(v185)>1e12) { *err=154; return; }
trace[153] = v185;
trace_kind[153] = k185;
double v186 = __dadd_rn(__dmul_rn(v147, v16), v182);
bool k186 = k147 && k16 && k182;
if (k186 && v186 == 0.0) v186 = 0.0;
if (!isfinite(v186) || fabs(v186)>1e12) { *err=155; return; }
trace[154] = v186;
trace_kind[154] = k186;
double v187 = __dmul_rn(v183, v138);
bool k187 = k183 && k138;
if (k187 && v187 == 0.0) v187 = 0.0;
if (!isfinite(v187) || fabs(v187)>1e12) { *err=156; return; }
trace[155] = v187;
trace_kind[155] = k187;
double v188 = __dmul_rn(v184, v142);
bool k188 = k184 && k142;
if (k188 && v188 == 0.0) v188 = 0.0;
if (!isfinite(v188) || fabs(v188)>1e12) { *err=157; return; }
trace[156] = v188;
trace_kind[156] = k188;
double v189 = __dmul_rn(v185, v146);
bool k189 = k185 && k146;
if (k189 && v189 == 0.0) v189 = 0.0;
if (!isfinite(v189) || fabs(v189)>1e12) { *err=158; return; }
trace[157] = v189;
trace_kind[157] = k189;
double v190 = __dmul_rn(v186, v150);
bool k190 = k186 && k150;
if (k190 && v190 == 0.0) v190 = 0.0;
if (!isfinite(v190) || fabs(v190)>1e12) { *err=159; return; }
trace[158] = v190;
trace_kind[158] = k190;
double v191 = __dadd_rn(v36, v187);
bool k191 = k36 && k187;
if (k191 && v191 == 0.0) v191 = 0.0;
if (!isfinite(v191) || fabs(v191)>1e12) { *err=160; return; }
trace[159] = v191;
trace_kind[159] = k191;
double v192 = __dadd_rn(v38, v188);
bool k192 = k38 && k188;
if (k192 && v192 == 0.0) v192 = 0.0;
if (!isfinite(v192) || fabs(v192)>1e12) { *err=161; return; }
trace[160] = v192;
trace_kind[160] = k192;
double v193 = __dadd_rn(v42, v189);
bool k193 = k42 && k189;
if (k193 && v193 == 0.0) v193 = 0.0;
if (!isfinite(v193) || fabs(v193)>1e12) { *err=162; return; }
trace[161] = v193;
trace_kind[161] = k193;
double v194 = __dadd_rn(v44, v190);
bool k194 = k44 && k190;
if (k194 && v194 == 0.0) v194 = 0.0;
if (!isfinite(v194) || fabs(v194)>1e12) { *err=163; return; }
trace[162] = v194;
trace_kind[162] = k194;
double v195 = ((v191 < v19) ? 1.0 : 0.0);
bool k195 = true;
if (k195 && v195 == 0.0) v195 = 0.0;
if (!isfinite(v195) || fabs(v195)>1e12) { *err=164; return; }
trace[163] = v195;
trace_kind[163] = k195;
double v196 = ((v192 < v19) ? 1.0 : 0.0);
bool k196 = true;
if (k196 && v196 == 0.0) v196 = 0.0;
if (!isfinite(v196) || fabs(v196)>1e12) { *err=165; return; }
trace[164] = v196;
trace_kind[164] = k196;
double v197 = ((v193 < v19) ? 1.0 : 0.0);
bool k197 = true;
if (k197 && v197 == 0.0) v197 = 0.0;
if (!isfinite(v197) || fabs(v197)>1e12) { *err=166; return; }
trace[165] = v197;
trace_kind[165] = k197;
double v198 = ((v194 < v19) ? 1.0 : 0.0);
bool k198 = true;
if (k198 && v198 == 0.0) v198 = 0.0;
if (!isfinite(v198) || fabs(v198)>1e12) { *err=167; return; }
trace[166] = v198;
trace_kind[166] = k198;
double v199 = (v195 != 0.0 ? v19 : v191);
bool k199 = (v195 != 0.0 ? k19 : k191);
if (k199 && v199 == 0.0) v199 = 0.0;
if (!isfinite(v199) || fabs(v199)>1e12) { *err=168; return; }
trace[167] = v199;
trace_kind[167] = k199;
double v200 = (v196 != 0.0 ? v19 : v192);
bool k200 = (v196 != 0.0 ? k19 : k192);
if (k200 && v200 == 0.0) v200 = 0.0;
if (!isfinite(v200) || fabs(v200)>1e12) { *err=169; return; }
trace[168] = v200;
trace_kind[168] = k200;
double v201 = (v197 != 0.0 ? v19 : v193);
bool k201 = (v197 != 0.0 ? k19 : k193);
if (k201 && v201 == 0.0) v201 = 0.0;
if (!isfinite(v201) || fabs(v201)>1e12) { *err=170; return; }
trace[169] = v201;
trace_kind[169] = k201;
double v202 = (v198 != 0.0 ? v19 : v194);
bool k202 = (v198 != 0.0 ? k19 : k194);
if (k202 && v202 == 0.0) v202 = 0.0;
if (!isfinite(v202) || fabs(v202)>1e12) { *err=171; return; }
trace[170] = v202;
trace_kind[170] = k202;
double v203 = ((v199 > v20) ? 1.0 : 0.0);
bool k203 = true;
if (k203 && v203 == 0.0) v203 = 0.0;
if (!isfinite(v203) || fabs(v203)>1e12) { *err=172; return; }
trace[171] = v203;
trace_kind[171] = k203;
double v204 = ((v200 > v20) ? 1.0 : 0.0);
bool k204 = true;
if (k204 && v204 == 0.0) v204 = 0.0;
if (!isfinite(v204) || fabs(v204)>1e12) { *err=173; return; }
trace[172] = v204;
trace_kind[172] = k204;
double v205 = ((v201 > v20) ? 1.0 : 0.0);
bool k205 = true;
if (k205 && v205 == 0.0) v205 = 0.0;
if (!isfinite(v205) || fabs(v205)>1e12) { *err=174; return; }
trace[173] = v205;
trace_kind[173] = k205;
double v206 = ((v202 > v20) ? 1.0 : 0.0);
bool k206 = true;
if (k206 && v206 == 0.0) v206 = 0.0;
if (!isfinite(v206) || fabs(v206)>1e12) { *err=175; return; }
trace[174] = v206;
trace_kind[174] = k206;
double v207 = (v203 != 0.0 ? v20 : v199);
bool k207 = (v203 != 0.0 ? k20 : k199);
if (k207 && v207 == 0.0) v207 = 0.0;
if (!isfinite(v207) || fabs(v207)>1e12) { *err=176; return; }
trace[175] = v207;
trace_kind[175] = k207;
double v208 = (v204 != 0.0 ? v20 : v200);
bool k208 = (v204 != 0.0 ? k20 : k200);
if (k208 && v208 == 0.0) v208 = 0.0;
if (!isfinite(v208) || fabs(v208)>1e12) { *err=177; return; }
trace[176] = v208;
trace_kind[176] = k208;
double v209 = (v205 != 0.0 ? v20 : v201);
bool k209 = (v205 != 0.0 ? k20 : k201);
if (k209 && v209 == 0.0) v209 = 0.0;
if (!isfinite(v209) || fabs(v209)>1e12) { *err=178; return; }
trace[177] = v209;
trace_kind[177] = k209;
double v210 = (v206 != 0.0 ? v20 : v202);
bool k210 = (v206 != 0.0 ? k20 : k202);
if (k210 && v210 == 0.0) v210 = 0.0;
if (!isfinite(v210) || fabs(v210)>1e12) { *err=179; return; }
trace[178] = v210;
trace_kind[178] = k210;
double v211 = v108;
bool k211 = k108;
if (k211 && v211 == 0.0) v211 = 0.0;
if (!isfinite(v211) || fabs(v211)>1e12) { *err=180; return; }
trace[179] = v211;
trace_kind[179] = k211;
double v212 = (double)tick;
bool k212 = true;
if (k212 && v212 == 0.0) v212 = 0.0;
if (!isfinite(v212) || fabs(v212)>1e12) { *err=181; return; }
trace[180] = v212;
trace_kind[180] = k212;
state[0] = v33;
state_kind[0] = k33;
state[1] = v207;
state_kind[1] = k207;
state[2] = v34;
state_kind[2] = k34;
state[3] = v208;
state_kind[3] = k208;
state[4] = v105;
state_kind[4] = k105;
state[5] = v106;
state_kind[5] = k106;
state[6] = v105;
state_kind[6] = k105;
state[7] = v209;
state_kind[7] = k209;
state[8] = v106;
state_kind[8] = k106;
state[9] = v210;
state_kind[9] = k210;
state[10] = v107;
state_kind[10] = k107;
state[11] = v107;
state_kind[11] = k107;
state[12] = v107;
state_kind[12] = k107;
state[13] = v183;
state_kind[13] = k183;
state[14] = v153;
state_kind[14] = k153;
state[15] = v154;
state_kind[15] = k154;
state[16] = v184;
state_kind[16] = k184;
state[17] = v157;
state_kind[17] = k157;
state[18] = v158;
state_kind[18] = k158;
state[19] = v185;
state_kind[19] = k185;
state[20] = v161;
state_kind[20] = k161;
state[21] = v162;
state_kind[21] = k162;
state[22] = v186;
state_kind[22] = k186;
state[23] = v165;
state_kind[23] = k165;
state[24] = v166;
state_kind[24] = k166;
}
