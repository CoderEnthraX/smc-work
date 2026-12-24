#pragma once
#include <string>
#include <vector>
#include <cmath>
#include <cstdio>
#include <cstdlib>
typedef std::string string; typedef unsigned long ulong; typedef unsigned short ushort;
template <class T> class MqlArr { public: std::vector<T> v; T &operator[](int i) { return v.at(i); } };
template <> class MqlArr<bool> { public: std::vector<char> v; char &operator[](int i) { return v.at(i); } };
template <class T> int ArraySize(MqlArr<T> &a) { return (int)a.v.size(); }
template <class T> int ArrayResize(MqlArr<T> &a, int n) { a.v.resize(n); return n; }
inline bool MathIsValidNumber(double x) { return std::isfinite(x); }
inline double MathArcsin(double x) { return std::asin(x); }
inline double MathFloor(double x) { return std::floor(x); } inline double MathCeil(double x) { return std::ceil(x); } inline double MathRound(double x) { return std::round(x); }
inline double NormalizeDouble(double x,int d){double p=std::pow(10.0,d);return std::round(x*p)/p;}
inline double MathAbs(double x) { return std::fabs(x); } inline double MathSqrt(double x) { return std::sqrt(x); } inline double MathPow(double a,double b) { return std::pow(a,b); }
inline double MathMax(double a,double b) { return a>b?a:b; } inline double MathMin(double a,double b) { return a<b?a:b; }
inline string IntegerToString(long v) { return std::to_string(v); }
inline string DoubleToString(double v,int d) { char b[400]; snprintf(b,400,"%.*f",d,v); return b; }
inline int StringLen(const string&s) { return (int)s.size(); }
inline string StringSubstr(const string&s,int p,int n=-1) { if (p<0||p>=(int)s.size()) return ""; return n<0?s.substr(p):s.substr(p,n); }
inline int StringFind(const string&s,const string&f,int st=0) { size_t r=s.find(f,st); return r==string::npos?-1:(int)r; }
inline ushort StringGetCharacter(const string&s,int i) { return (ushort)(unsigned char)s[i]; }
inline long StringToInteger(const string&s) { return atol(s.c_str()); }
inline double StringToDouble(const string&s) { return atof(s.c_str()); }
inline void StringToUpper(string&s) { for (auto&c:s) c=(char)toupper(c); }
inline int StringTrimLeft(string&s) { size_t i=0; while(i<s.size()&&s[i]==' ')i++; s.erase(0,i); return (int)i; }
inline int StringTrimRight(string&s) { int n=0; while(!s.empty()&&s.back()==' '){s.pop_back();n++;} return n; }
inline string S_(const char*x) { return x; }
template <class T> T *GetPointer(T *x) { return x; }
