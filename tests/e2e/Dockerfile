# Headless MuseScore 3.6.2 for end-to-end plugin tests. Build from the repo root:
#   docker build -f tests/e2e/Dockerfile -t fingering-diagram-e2e .
#
# The AppImage is x86_64 only and runs under emulation on arm64 hosts.
# It is unpacked with unsquashfs, which needs neither FUSE nor the AppImage runtime.

# Fiati v0.4 is the installed font. v0.3, whose zero-width glyphs MuseScore 3.7+
# does not draw, is kept for the outdated-font scenario.
FROM ghcr.io/eduardomourar/fiati:0.4 AS fiati
FROM ghcr.io/eduardomourar/fiati:0.3 AS fiati-old

FROM --platform=linux/amd64 ubuntu:20.04 AS extract
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends ca-certificates curl squashfs-tools python3 >/dev/null
RUN set -e; \
    curl -fsSL -o /app.AppImage https://github.com/musescore/MuseScore/releases/download/v3.6.2/MuseScore-3.6.2.548021370-x86_64.AppImage; \
    offset=$(python3 -c "import struct;d=open('/app.AppImage','rb').read(64);sh,=struct.unpack_from('<Q',d,0x28);es,n=struct.unpack_from('<HH',d,0x3A);print(sh+es*n)"); \
    unsquashfs -q -o "$offset" -d /ms /app.AppImage >/dev/null; \
    rm /app.AppImage

FROM --platform=linux/amd64 ubuntu:20.04
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends \
    libegl1 libgl1 libglx0 libfontconfig1 libfreetype6 libxkbcommon0 libxkbcommon-x11-0 libdbus-1-3 libnss3 \
    libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-randr0 libxcb-render-util0 libxcb-shape0 libxcb-xinerama0 \
    libxcb-xkb1 libx11-xcb1 libpulse0 libjack-jackd2-0 libxrender1 libxi6 libsm6 libice6 libxcomposite1 libxdamage1 \
    libxfixes3 libxrandr2 libxtst6 libxcursor1 fontconfig fonts-dejavu-core xvfb xauth python3 \
    libasound2 libglib2.0-0 libportaudio2 \
    >/dev/null && rm -rf /var/lib/apt/lists/*
COPY --from=extract /ms /opt/ms
COPY --from=fiati /fiati-regular.otf /usr/local/share/fonts/fiati-regular.otf
COPY --from=fiati-old /fiati-regular.otf /opt/fiati-original.otf
RUN fc-cache -f
WORKDIR /work
