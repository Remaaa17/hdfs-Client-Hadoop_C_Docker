ARG PYSPARK_VERSION=3.5.0
FROM jupyter/pyspark-notebook:spark-${PYSPARK_VERSION}

USER root

# Install system dependencies
RUN apt-get update && apt-get install -y \
    openjdk-11-jdk-headless \
    wget \
    && rm -rf /var/lib/apt/lists/*

USER jovyan

# Install Python packages for big data processing
RUN pip install --no-cache-dir \
    pyspark==${PYSPARK_VERSION} \
    kafka-python \
    hdfs \
    pymongo \
    psycopg2-binary \
    pandas \
    numpy \
    matplotlib \
    seaborn \
    scikit-learn \
    pyarrow \
    fastparquet

# Set Spark environment variables
ENV SPARK_HOME=/usr/local/spark
ENV PYTHONPATH=$SPARK_HOME/python:$SPARK_HOME/python/lib/py4j-*-src.zip:$PYTHONPATH

WORKDIR /home/jovyan/work
