**---
title: Testing an AWS Lambda using Python
description: "'How to' guide detailing how to create an AWS Lambda using Python & Image Mode"
tags:
    - AWS
    - Lambda
    - Python
    - "'How To' Guide"
---


| Previous                                                        	 | Current 	  | Next                                                       	                            |
|-------------------------------------------------------------------|------------|-----------------------------------------------------------------------------------------|
| [ Coding ]( /data/machine-learning/how-to/create-lambda/coding) 	 | Testing  	 | [ Automated Testing ]( /data/machine-learning/how-to/create-lambda/automated-testing) 	 |


## Just running it

The most basic form of testing is to just run the code - does it do what you expect? if yes then great, the code works.




## Just running it, but in Docker

The level above running it and seeing if it works is to run it an environment identical to AWS - docker allows us to do this easily.

:::tip

This will catch errors such as:
- writing files to read-only locations
- missing drivers on linux
- missing packages
- missing environment variables
:::

### Crafting a `Dockerfile`

Create a file at the top level called `Dockerfile`, this is a set of instructions on how to build your container.
The most basic `Dockerfile` could be

```dockerfile
FROM public.ecr.aws/lambda/python3.10
```

which would just copy the image when building.
We want to add our code, and also our dependencies - so we add more instructions

```dockerfile
FROM public.ecr.aws/lambda/python3.10

COPY poetry.lock pyproject.toml ${LAMBDA_TASK_ROOT}/

RUN pip install poetry==1.5.1 \
    && cd ${LAMBDA_TASK_ROOT} \
    && poetry config virtualenvs.create false \
    && poetry install --only=main --no-interaction --no-ansi

COPY src/ ${LAMBDA_TASK_ROOT}

CMD [ "app.handler" ]
```

:::note Breakdown

We can skip some of the work by stating a base image we want to start **.**
```dockerfile
FROM public.ecr.aws/lambda/python3.10
```
This image is created by AWS, as a base for Python 3.10 Lambda functions.
If we didnt do this, we would have to maintain lots more packages - increasing complexity, and build time.

The second line **copies** our dependency configuration to the `${LAMBDA_TASK_ROOT}/` directory - an environment variable set by AWS in their base image
```dockerfile
COPY poetry.lock pyproject.toml ${LAMBDA_TASK_ROOT}/
```

AWS describe this directory as the [directory that contains function code](https://docs.aws.amazon.com/lambda/latest/dg/runtimes-custom.html).


Using the dependency configuration previously copied over, we **run** the installation process for our dependency manager (poetry), and then install our dependencies.
```dockerfile
RUN pip install poetry==1.5.1 \
    && cd ${LAMBDA_TASK_ROOT} \
    && poetry config virtualenvs.create false \
    && poetry install --only=main --no-interaction --no-ansi
```
There are a few options such as
- `virtualenvs.create false` which prevents poetry from creating a virtual environment - usually this is desirable when developing locally and we are managing several sets of dependencies for each project, but in docker images we only want 1 set of dependencies.
- `--only=main` - we only want to install the core packages required to make the lambda work, we might have extra dev dependencies to aid development.
- `--no-interaction` - disables the interactive questionnaire style prompts - these dont work in docker, but are nice for local dev.
- `--no-ansi` - disables the ANSI output, sometimes the ANSI characters can break things - we dont need this to look nice


After the dependencies are installed we **copy** over our source files, our code - again to the `${LAMBDA_TASK_ROOT}` directory

```dockerfile
COPY src/ ${LAMBDA_TASK_ROOT}
```
We do this after installing our dependencies because of docker's caching process, if it detects no changes, it will use a copy of the previous build.
This enables rapid building if we are just making changes to code, and not installing any new packages.


Finally, we tell docker what **command** it should run when the image is booted up.
```dockerfile
CMD [ "app.handler" ]
```
The base image we started with tells docker it is expecting a python file, so we just need to specify where it will be.
In this case, it is in the file `app` and the function is called `handler`.
:::

This is an example of a fairly simple `Dockerfile`, some common additions might be some OS-packages (such as DB Drivers), these would go before copying your dependency configurations.

This `Dockerfile` is extended in later sections to add more functionality.

### Building a Docker Image

Building an image once you have a `Dockerfile` is quick.

Using your Ubuntu shell;
```shell
docker build -t my-first-lambda .
```
where `-t` is **t**agging the image with a name, and `.` is telling docker where to find the `Dockerfile`

:::tip

You do not have to pass a `-t {name}` but you are making more work for yourself.
We will reference it later.

If you do not, docker will not assign a name, and you will have to manually find the `IMAGE ID` using `docker image ls` (its likely the most recently built image)


Additionally, you could pass a `TAG` which is a version of the image. The convention for the tag is `-t {name}:{tag}` so in our case `-t my-first-lambda:0.1`. However, docker will automatically assign a tag of `latest` which is fine for local development, and we will use build scripts to automate tagging in a later section.

:::

:::caution
If you do get an error, just check if you are in the wrong directory, the `.` is telling docker that the `Dockerfile` is in the folder you are currently in.
:::


### Running a Docker Container

Running images can be more complex than building the image, lambda images need a few components.

```shell
docker run -it --rm --env-file .env -p 9000:8000 my-first-lambda
```

Breaking down what each bit does
- `docker` - tell Ubuntu we want to use the docker package
- `run` - tell docker which command we want
- `-it` - adds a terminal driver (so we can see the containers connection session, for lambda it looks like cloudwatch logs)
- `--rm` - automatically delete the container when we close it
- `--env-file .env` - passes a local file `.env`, and sets the variables as environment variables (we want to leverage these)
- `-p 9000:8000` -  Publish the port 8000 of the container, to 9000 on your machine.
- `my-first-lambda` - the `{name}` specified by `-t` in the build phase. or the Image ID if you didn't read the tip ;)


This will start up your container, and you should see a console log pop up. this is the lambda runtime.

```shell
❯ docker run -it --rm --env-file .env -p 9000:8080 my-first-lambda
15 Aug 2023 10:41:49,044 [INFO] (rapid) exec '/var/runtime/bootstrap' (cwd=/var/task, handler=)
```

Great stuff! You are running a lambda container locally.

### Invoking Lambda

Running your lambda container is cool - but invoking it is far cooler.

You have 2 options:
- [Postman](https://www.postman.com/) (alternative api platforms are available)
- `cURL`

The concept for both is the same, we want to send requests to the container, using its url
```shell
http://localhost:9000/2015-03-31/functions/function/invocations
```
Where the `9000` is the port set above.

:::tip
I use 9000 as my default lambda port for local dev, so it does not clash with any other things I am working on.

Common ports are (but not limited to)
- 80 HTTP
- 443 HTTPS
- 8000 HTTP dev client
- 8080 HTTP dev client
:::

#### Postman

We want to add our local lambda container as an API

1. Select APIs in the sidebar and select '+' or 'New'
2. Create a new 'HTTP Request'
3. Enter a name for your request
4. Enter your request URL (the one above)
5. Create a Request Body
    - Select the `Body` subheader
    - Select `raw`
    - And change `Text` to `JSON`
    - Add your JSON Body
6. Send it!


#### cURL

If you didn't want to install postman, and learn the interface, you could use good ol' cURL (pronounced curl).
cURL is a command line client for URL, it takes some patience and copy and pasting to create curl commands.

An example for downloading google.com is
```shell
curl www.google.com
```
Easy right? Well not exactly, as we want to send data and set more parameters for lambda

```shell
curl -v 'http://localhost:9000/2015-03-31/functions/function/invocations' \
-H 'content-type: application/json' \
-d '{ "example": "test" }'
```

breaking down the components of this command:
- `-v` - verbose, prints out lots more stuff - useful for debugging and local testing
- `-H` - headers, lets us set the content-type of the request
- `-d` - data, the data content of the request

Managing various example payloads to try is one of the benefits of using a dedicated tool like postman.

:::caution
The data passed with `-d` is passed exactly as formatted on your command line.

From the [cUrl docs](https://curl.se/docs/manpage.html#-d)
> The data for this option is passed on to the server exactly as provided on the command line. curl will not convert it, change it or improve it. It is up to the user to provide the data in the correct form.

this bit makes cURL hard to use for complex requests.

:::

If your lambda does what you would expect it to do, then great - you have tested that it works!

## Unit Testing

The prior method of testing 'Does it run?' only works if you have a single simple function - unless you are going to test every possible input using cURL or postman requests.

:::tip
You should test every possible input using cURL or postman

To check it can do everything you expect it to do.
:::

However, relying on API tests require that you create code, build the image, run the container, run the API tests.

We can incorporate a much faster feedback loop, and ensure our code does precisely as we expect by creating unit tests.


Unit testing is, roughly speaking, testing bits of your code in isolation with test code.
- Running the tests becomes automate-able and repeatable
- You can test at a much more granular level than point-and-click testing via a GUI

However, if you need to do things like write files to S3, or open a database connection it is an integration test. Integration tests are a good thing, but should not be confused with unit tests. Unit test code should be short, sweet and quick to execute.


### Setup

Getting ready for unit tests is easy. You have some code you want to verify the functionality of. And you write some code that checks it does that.

```python
def add(x, y):
    return x, y

def test_add():
    assert add(1, 1) == 2
```

Boom! code is tested.

Well... not quite.

To make maximum use of our tests we want to be able to run the tests all at once, so we must structure our code to do so.

Firstly install `pytest` to our poetry dev dependencies
```shell
poetry add --group dev pytest
```

And then if it does not yet exist create a `tests/` directory. And within that directory create two new files
- `__init__.py` - python module required files
- `test_app.py` - our unit tests

So your file tree should look something like:

```shell
  > /src
  + /tests
  +   __init__.py
  +   test_app.py
    .gitignore
    .python-version
    Dockerfile
    README.md
    poetry.lock
    pyproject.toml
```

The testing library used is `pytest`, we use this over alternatives for its simplicity in understanding tests, so simple the example test given above is a valid test.

Pytest have a handy [get started guide](https://docs.pytest.org/en/7.4.x/getting-started.html#getstarted) for understanding in more detail. But this will focus on creating a few example tests.

For unit tests to be effective, we should test expected behaviour by providing an example and checking the function deals with it properly
- that could be `add(1, 1)` and expecting `2`
- but also `add(27526434567679871, 77213095906900659)` and `104739530474580530`
- or `add("banana", 1)` and expecting an error (incorrect type)
- or `add([1, 1])` and expecting an error (unexpected input)


:::tip
You can generate unit tests using PyCharms AI Assistant or any LLM.

Just be careful that the tests are doing what you expect, and are as simple as possible. Sometimes LLMs can be overzealous with mocking and patching functions.

:::

The ultimate goal of unit testing, is to test for every possible scenario, and handle everything gracefully - but that is rarely possible in complex systems.
So our goal is to test every line of code authored, a concept called coverage. It is used because its a simple metric to determine how well tested a piece of code is. We are aiming for as close to 100%.

:::caution

Realistically, >80% is achievable for every lambda function.

But as the saying goes, don't spend 80% of your time on the last 20%.

Most parts of your applications should be abstracted into functions that can easily be tested, however.
:::

### Creating


#### LLM Route

To create tests using an AI assistant:
1. pick a function to test (something from `app.py`)
2. Select it all
3. Ask AI to "Generate unit tests using pycharm" - you might need to re-word it based on your scenario
4. Copy these into the appropriate location (if the function is within `src/app.py` the correct location is simply `tests/test_app.py`)
5. Run your test, validating it works - use the debugger to make sure it is doing exactly what it looks like.
6. If they fail, provide the error, and ask the LLM to fix it until they are fixed


#### Manually

Writing tests manually starts the same.
1. pick a function to test

```python
def get_records(event) -> tuple[int, dict]:
    return len(event["Records"]), event["Records"]
```

2. write a function named `test_get_records` in your `test_app.py` file

```python
@pytest.fixture
def event_data():
    return {
        "Records": [
            {"id": 1, "name": "Record1"},
            {"id": 2, "name": "Record2"},
            {"id": 3, "name": "Record3"},
        ]
    }


def test_get_records(event_data):
    record_count, records = get_records(event_data)
    assert record_count == 3
    assert isinstance(records, list)
    assert records == event_data["Records"]
```

:::tip
In this example a pytest fixture is used to provide the example data - this convention allows for easier reading of unit tests if we wanted to reuse our event data.

They are abstract at first, but make life easier as we can create many examples of both good and bad.
:::

:::note
Testing other functions is provided as an exercise to the reader.

Solutions are available within the example GitHub repo.

:::


### Running

If your filetree looks like the example above, you can run these tests with just
```shell
pytest
```
it will automatically find all the tests written, and then run them.

TODO : Add image


To generate a coverage value, we first add the `pytest` addon
```shell
poetry add --group dev pytest-cov
```

and generate a coverage report

```shell
pytest --cov-report --cov=src tests/
```

breaking this down, we ask pytest to create a coverage report using `--cov-report`, based on the directory `src` by running the tests within `/tests`.
This gives a score for each file, and an overall coverage score.

You can generate an interactive HTML report too
```shell
coverage html
```
which creates a `/htmlcov` directory, inside is a `index.html` which when opened within a browser provides an interactive interface for seeing which lines are tested and which need more attention.



## Integration Testing


A great addition to a unit tests are integration tests, where unit tests run as individual functions, integration tests test the entire application

An example would be
```python
def get_s3_bucket(event):
    return event["bucket"]

def upload_object(bucket, key):
    s3.upload(bucket, key)

upload_object(get_s3_bucket(event), key)
```

At first glance, this would work - and with unit testing this would work.
But `get_s3_bucket` actually returns an S3 uri, not the string of a bucket - which `upload_object` expects.










# What's Next

| Previous                                                        	 | Current 	  | Next                                                       	                            |
|-------------------------------------------------------------------|------------|-----------------------------------------------------------------------------------------|
| [ Coding ]( /data/machine-learning/how-to/create-lambda/coding) 	 | Testing  	 | [ Automated Testing ]( /data/machine-learning/how-to/create-lambda/automated-testing) 	 |
