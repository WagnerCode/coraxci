#!/bin/bash
# Скриптом делаем из шаблона отдельный файл для стейта TF
sed s/CUSTOMENV/sg-common-pangolin/ < backend.tf.template > backend.tf
cat backend.tf
