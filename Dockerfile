FROM debian:trixie-slim

# Programs that wisecow.sh needs
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        cowsay fortune-mod fortunes-min netcat-openbsd && \
    rm -rf /var/lib/apt/lists/*

# cowsay and fortune are installed in /usr/games
ENV PATH="/usr/games:${PATH}"

# Run as a normal user instead of root.
# The user owns /app because wisecow.sh creates a file there.
RUN useradd --create-home --home-dir /app wisecow
WORKDIR /app
COPY --chmod=755 wisecow.sh .
USER wisecow

EXPOSE 4499
CMD ["./wisecow.sh"]
