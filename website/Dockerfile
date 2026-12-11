FROM ghcr.io/nginx/nginx-unprivileged:1.30.9-alpine@sha256:46616058d7d2fc49ef4c690a474cff668ad5a97e161e1e76b71d66a764c24330

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY site/ /srv/turtle_ai_docs/

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s \
    CMD ["/bin/busybox", "wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/build_info.json"]
