#!/usr/bin/env python3
"""Build local LHa research encoder/tracer from a separately obtained archive.

The upstream project has its own redistribution terms. This script does not
bundle or redistribute upstream code; output is intended for local testing.
"""
import argparse,hashlib,os,subprocess,tarfile,tempfile
from pathlib import Path
EXPECTED='cdc78c351f5e70fc17593b5887079f15c493054d3634a8bc3fa6a8607791b978'
CONFIG='''#define STDC_HEADERS 1
#define HAVE_INTTYPES_H 1
#define HAVE_STDINT_H 1
#define HAVE_UNISTD_H 1
#define HAVE_PWD_H 1
#define HAVE_GRP_H 1
#define HAVE_UID_T 1
#define HAVE_GID_T 1
#define HAVE_UINT64_T 1
#define HAVE_SSIZE_T 1
#define HAVE_SYS_TIME_H 1
#define TIME_WITH_SYS_TIME 1
#define HAVE_UTIME_H 1
#define HAVE_DIRENT_H 1
#define HAVE_FNMATCH_H 1
#define HAVE_LIMITS_H 1
#define HAVE_FSEEKO 1
#define HAVE_FTELLO 1
#define HAVE_STRCHR 1
#define HAVE_MEMCPY 1
#define HAVE_STDLIB_H 1
#define HAVE_GETTIMEOFDAY 1
#define GETTIMEOFDAY_HAS_2ND_ARG 1
#define HAVE_STRERROR 1
#define HAVE_LSTAT 1
#define HAVE_SYMLINK 1
#define HAVE_READLINK 1
#define HAVE_FCHMOD 1
#define HAVE_FCHOWN 1
#define HAVE_MKSTEMP 1
#define HAVE_MKTIME 1
#define HAVE_STRDUP 1
#define HAVE_MKDIR 1
#define HAVE_FTRUNCATE 1
#define HAVE_GETOPT_LONG 1
#define DEFAULT_LZHUFF_METHOD LZHUFF5_METHOD_NUM
#define PLATFORM "linux"
#define LHA_CONFIGURE_OPTIONS "temporary local build"
#define PACKAGE_VERSION "local-experiment"
#define RETSIGTYPE void
#define HAVE_MEMSET 1
#define HAVE_MEMMOVE 1
#define PACKAGE_NAME "lha"
#define ADDITIONAL_SUFFIXES ""
#define TMP_FILENAME_TEMPLATE "/tmp/lhXXXXXX"
'''
SOURCES='append bitio crcio dhuf extract header indicator larc lhadd lharc lhext lhlist maketbl maketree patmatch shuf slide util getopt_long pm2 pm2hist pm2tree support_utf8'.split()

def main():
 p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('outdir',type=Path);p.add_argument('--cc',default='gcc');a=p.parse_args()
 with a.archive.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 if h!=EXPECTED:raise ValueError('unexpected upstream source archive SHA-256')
 out=a.outdir.resolve();out.mkdir(parents=True,exist_ok=False)
 with tempfile.TemporaryDirectory(prefix='yangus-lha-source-') as temp:
  dest=Path(temp)
  with tarfile.open(a.archive,'r:gz') as t:t.extractall(dest,filter='data')
  roots=list(dest.iterdir())
  if len(roots)!=1 or not roots[0].is_dir():raise ValueError('unexpected archive layout')
  src=roots[0]/'src';(src/'config.h').write_text(CONFIG)
  huf=(src/'huf.c').read_text();marker='blocksize = getbits(16);';buffer='bufsiz = 16 * 1024 *2;'
  if huf.count(marker)!=1 or huf.count(buffer)!=1:raise ValueError('unexpected source version')
  for name,code in [('lha-8192',huf.replace(buffer,'bufsiz = 8192;')),('lha-tracer',huf.replace(marker,'blocksize = getbits(16); fprintf(stderr, "LHA_BLOCK %u\\n", blocksize);'))]:
   custom=dest/(name+'.c');custom.write_text(code)
   cmd=[a.cc,'-w','-O2','-include','libgen.h','-DHAVE_CONFIG_H','-I'+str(src),'-o',str(out/name),*[str(src/(x+'.c')) for x in SOURCES],str(custom)]
   subprocess.run(cmd,check=True)
   subprocess.run([str(out/name),'--version'],check=True,stdout=subprocess.DEVNULL)
 for name in ('lha-8192','lha-tracer'):
  with (out/name).open('rb') as f:print(name,hashlib.file_digest(f,'sha256').hexdigest())
 print('Local experimental build only; upstream licensing and compatibility limitations apply.')
if __name__=='__main__':main()
