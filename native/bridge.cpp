// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 Focus Proof contributors
// Focus Proof RGB adapter. The three methods in methods.inc are taken verbatim
// from Meta Spectrum's LibJpegCompressor.cpp (see Spectrum-LICENSE).
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
#include <setjmp.h>
extern "C" {
#include <jpeglib.h>
#include <jpegint.h>
}
#ifdef _WIN32
#define EXPORT extern "C" __declspec(dllexport)
#else
#define EXPORT extern "C" __attribute__((visibility("default")))
#endif
namespace std {using ::size_t;}
namespace image {enum class ChromaSamplingMode {S444,S420}; namespace pixel {using Specification=int;}}
struct Settings {
    int flags;
    bool useTrellis()const{return flags&1;}
    bool useProgressive()const{return flags&2;}
    bool useOptimizeScan()const{return flags&4;}
    bool useCompatibleDcScanOpt()const{return flags&8;}
    bool usePsnrQuantTable()const{return flags&16;}
};
struct LibJpegCompressor {
    jpeg_compress_struct libJpegCompressInfo;
    jpeg_error_mgr err;
    jmp_buf jump;
    unsigned char *buf;
    unsigned long length;
    int quality;
    bool writtenLastScanline;
    struct {
        struct { Settings jpeg; struct {bool interpretMetadata(){return false;}} general; } configuration;
        struct { int pixelSpecification; image::ChromaSamplingMode chromaSamplingMode;
                 struct {unsigned width;} size;
                 struct {bool empty(){return true;}} metadata; } imageSpecification;
    } _options;
    void ensureReadyForWriteScanline();
    void finishIfLastScanlineWritten();
    void internalWriteScanline(JSAMPROW,size_t,const int&);
};
#define writeMetadata(...) ((void)0)
#define SPECTRUM_ENFORCE_IF_NOT(x) do{if(!(x))longjmp(jump,1);}while(0)
#define SPECTRUM_ENFORCE_IF(x) SPECTRUM_ENFORCE_IF_NOT(!(x))
#define SPECTRUM_ERROR_CSTR_IF_NOT(x,...) SPECTRUM_ENFORCE_IF_NOT(x)
#include "methods.inc"
static void fail(j_common_ptr j){
    longjmp(reinterpret_cast<LibJpegCompressor*>(j)->jump,1);
}
EXPORT void fp_free(void *p){free(p);}
EXPORT int fp_encode(unsigned char *pixels,int w,int h,int quality,int flags,unsigned char **result){
    if(!pixels||!result||w<=0||h<=0||w>65000||h>65000||(long long)w*h>90000000||quality<10||quality>95)return -1;
    *result=nullptr;
    auto *s=(LibJpegCompressor*)calloc(1,sizeof(LibJpegCompressor));
    if(!s)return -2;
    auto *c=&s->libJpegCompressInfo;
    c->err=jpeg_std_error(&s->err);
    s->err.error_exit=fail;
    if(setjmp(s->jump)){
        jpeg_destroy_compress(c);
        free(s->buf);free(s);return -3;
    }
    jpeg_create_compress(c);
    c->input_components=3;c->in_color_space=JCS_RGB;
    c->image_width=w;c->image_height=h;
    jpeg_set_defaults(c);
    jpeg_mem_dest(c,&s->buf,&s->length);
    s->quality=quality;
    s->_options.configuration.jpeg.flags=flags;
    s->_options.imageSpecification.chromaSamplingMode=(flags&32)?image::ChromaSamplingMode::S444:image::ChromaSamplingMode::S420;
    s->_options.imageSpecification.size.width=w;
    for(int i=0;i<h;i++)s->internalWriteScanline(pixels+3*w*i,w,0);
    jpeg_destroy_compress(c);
    *result=s->buf;
    int count=(int)s->length;
    free(s);
    return count;
}
