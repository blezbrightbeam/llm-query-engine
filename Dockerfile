FROM public.ecr.aws/lambda/python:3.10

MAINTAINER Zuto Data Engineering <data.squad@zuto.com>

COPY poetry.lock pyproject.toml ${LAMBDA_TASK_ROOT}/

RUN pip install poetry==1.5.1 \
    && cd ${LAMBDA_TASK_ROOT} \
    && poetry config virtualenvs.create false \
    && poetry install --no-dev --no-interaction --no-ansi

COPY src/ ${LAMBDA_TASK_ROOT}

CMD [ "app.handler" ]
