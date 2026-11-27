FROM debian:bookworm-slim

LABEL image.author="heinrichhoza1.02@gmail.com"

RUN groupadd webrunner \
 && useradd -ms /bin/bash -g webrunner webrunner

ENV APACHE_LOG_DIR=/var/log/apache2 \
    APACHE_PID_FILE=/var/run/apache2/apache2.pid \
    APACHE_RUN_DIR=/var/run/apache2 \
    APACHE_RUN_USER=webrunner \
    APACHE_RUN_GROUP=webrunner \
    APACHE_SERVER_NAME=webrunner \
    SSL_CERTIFICATE_FILE="/certs/rgc/live/repercussivegaming.center/fullchain.pem" \
    SSL_CERTIFICATE_KEY_FILE="/certs/rgc/live/repercussivegaming.center/privkey.pem"

RUN apt update \
 && apt install -y \
          apache2 \
          apache2-dev \
          apache2-utils \
          python3.11 \
          python3.11-venv \
          python3-pip \
          libapache2-mod-wsgi-py3 \
          policycoreutils \
 && apt clean \
 && apt autoremove \

 && mkdir /web \
 && mkdir /web/api \
 && chown -R webrunner:webrunner /web \
 && mkdir /var/log/service \
 && echo "" > /var/log/service/out.log \
 && chown -R webrunner:webrunner /var/log/service \

 && echo "" >> /etc/apache2/apache2.conf \
 && echo "ServerName $APACHE_SERVER_NAME" >> /etc/apache2/apache2.conf \

 && mkdir -p /mnt/certs \
 && chown -R webrunner:webrunner /mnt/certs \
 && mkdir -p /certs \
 && chown -R webrunner:webrunner /certs \
 && restorecon -RvF /certs \
 && service apache2 restart

RUN chmod -R 744 /certs

COPY api/docker/requirements.txt /web
WORKDIR /web/api

USER webrunner

RUN python3 -m venv . \
 && chmod +x ./bin/activate \
 && . ./bin/activate \
 && ./bin/pip3.11 install wheel \
 && ./bin/pip3.11 install -r /web/requirements.txt
COPY api /web/api

CMD cp -R /mnt/certs /certs/rgc \
 && . ./bin/activate \
 && echo "" \
 && ls -al /certs \
 && echo "" \
 && ls -al /certs/rgc \
 && echo "" \
 && ls -al /certs/rgc/live \
 && echo "" \
 && mod_wsgi-express start-server index.py \
      --log-level debug --log-to-terminal --startup-log \
      --port 8080 \
      --https-port 8443 \
      --server-name repercussivegaming.center \
      --ssl-certificate-file "$SSL_CERTIFICATE_FILE" --ssl-certificate-key-file "$SSL_CERTIFICATE_KEY_FILE"