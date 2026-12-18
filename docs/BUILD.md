# 다시 빌드하기

Python 3(Pillow, NumPy, pycdlib, imageio-ffmpeg 등)과 원본 ISO, 글꼴 파일, `translation/`(저장소에 없음)이 필요합니다. `PYTHONUTF8=1`을 켜고 순서대로 실행합니다.

    python tools/extract_iso.py "원본.iso" work/iso   # work/iso 가 없을 때
    python tools/texdump.py         # work/tex 가 없을 때
    python tools/names.py           # 이름 표를 고쳤을 때
    python tools/build_text.py
    python tools/build_font.py
    python tools/imgkr.py
    python tools/imgkr3.py
    python tools/build_sfo.py
    python tools/build_movie.py     # 오프닝 자막, ffmpeg 는 imageio_ffmpeg 의 것
    python tools/build_iso.py

xdelta는 2차 압축 없이 만듭니다.

    xdelta3 -0 -e -f -s "원본.iso" "한글.iso" 패치.xdelta
