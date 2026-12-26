FROM httpd:2.4

# Activar los módulos de proxy de Apache
RUN sed -i \
    -e 's/^#LoadModule proxy_module/LoadModule proxy_module/' \
    -e 's/^#LoadModule proxy_http_module/LoadModule proxy_http_module/' \
    /usr/local/apache2/conf/httpd.conf

# Proxy hacia el orquestador
RUN echo 'ProxyPass "/predict-auto" "http://orchestrator_service:8002/predict-auto"' >> /usr/local/apache2/conf/httpd.conf \
    && echo 'ProxyPassReverse "/predict-auto" "http://orchestrator_service:8002/predict-auto"' >> /usr/local/apache2/conf/httpd.conf

# Copiar frontend
COPY frontend/ /usr/local/apache2/htdocs/

EXPOSE 80