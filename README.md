# Baby Tools World

This repository contains the source code of the 'Baby Tools World' which is a simple full stack shop application written in Python using Django 6.
The project was developed for educational purposes only and therefore has no claim to feature completeness, or only minimal claims regarding application security, user experience, or design.

> [!NOTE]
> This project assumes you already know the python programming language

## Table of Contents

- [Baby Tools World](#baby-tools-world)
  - [Table of Contents](#table-of-contents)
  - [Prerequisites](#prerequisites)
  - [Quickstart](#quickstart)
  - [Project Structure](#project-structure)
    - [Apps Overview](#apps-overview)
  - [Usage](#usage)
    - [Using the shop](#using-the-shop)
    - [Admin interface](#admin-interface)
    - [Configuration](#configuration)
    - [Running the linting tools](#running-the-linting-tools)
      - [When to run this](#when-to-run-this)
    - [Testing](#testing)
      - [Running tests](#running-tests)
    - [Running with a WSGI Server](#running-with-a-wsgi-server)
    - [Seeding the application with data](#seeding-the-application-with-data)
    - [Containerization](#containerization)
      - [Build an image](#build-an-image)
      - [Run a container](#run-a-container)
      - [Run the container on a vserver](#run-the-container-on-a-vserver)

## Prerequisites

In order to seamlessly interact with the repository and the software it contains you need the following tools preinstalled:

- Python Interpreter
- OCI-Compliant Container Engine (e.g. podman, docker, etc.)
- Editor/IDE of your choice (VSC, PyCharm, etc.)

## Quickstart

In order to quickly get started with the project follow these steps:

1. clone the repository
1. navigate to the repository
1. (optional) create a virtual environment with `python -m venv my-venv`
    1. activate the virtual environment:
        - on Windows run: `my-venv/Scripts/activate`
        - on MacOS/Linux run: `source my-venv/bin/activate`
1. install the project dependencies with `pip install -r requirements.txt`
1. configure required application environment variables
    - `cp example.env .env`
1. go to the `src` directory via `cd src`
1. prepare the database (create and apply migrations)
    1. `python manage.py makemigrations`
    1. `python manage.py migrate`
1. start the application with `python manage.py runserver`
1. verify the application is running by visiting `localhost:8000`
1. (optional) create a superuser by running: `python manage.py createsuperuser`

## Project Structure

- `.gitlab`: GitLab specific project files
- `.github`: GitHub specific project files
- `src`: application source code, containing the django project, apps, and other files
- `requirements.txt`: the project dependencies

### Apps Overview

The project is modularized into several apps:

- `products`: Manages product listings and categories
- `users`: Handles user authentication and registration.

Each app has its own `models.py`, `views.py`, `urls.py`, and `admin.py` files to encapsulate its functionality.

## Usage

### Using the shop

Open `localhost:8000` once the application is running:

- **Products**: browse all products or filter by category; each shows its average rating.
- **Product page**: details, tags, comments and up to 8 related products from the same category.
- **Ratings**: 1–5 stars with an optional comment. Guests can rate as often as they like; logged-in users have one rating per product, and submitting again updates it.

### Admin interface

Manage categories, products, tags and comments at `localhost:8000/admin/` with a superuser account (`python manage.py createsuperuser`).

**Tags:**

- **Create and edit** tags under *Products → Tags*. Each tag name must be unique.
- **Assign** tags to a product in its edit form, using the *Tags* field. A product can have any number of tags, or none.
- **Find** tags by searching by name or filtering by creation date. Sort the list by name, number of products or creation date.
- **Filter products by tag** in the product list, which also shows each product's tags.

> [!WARNING]
> A category can't be deleted while products still belong to it. Move or delete its products first.

### Configuration

To configure the project, follow these steps:

1. Copy the example environment file to the `src` directory: `cp example.env src/.env`.
    - the file needs to be stored next to the manage.py file in order to function properly.
    Other locations might also work but there is no guarantee, and in the last consequence you will need to update the project correspondingly.
2. Open your `src/.env` and set the required environment variables:
    - `ALLOWED_HOSTS`: provide a list of comma-separated values for the allowed host configuration => Defaults to `'localhost, 127.0.0.1, 0.0.0.0'`
    - `DEBUG`: Set to `True` for development or `False` for production. Defaults to `True`

### Running the linting tools

> [!tip]
> In order to run the routines below the required packages must be installed (done after running `pip install -r requirements.txt`).
>
> If you are using a virtual environment this also needs to be activated.

To run code-quality checks that check the code-style and formatting you can run the following commands in your terminal:

```bash
# to format the python code
black .
# to apply correct sorting for imports
isort .
```

#### When to run this

You should check the code-style before pushing the commits to the remote repository.
In case you forgot it and somehow violated a rule, the CI workflow will fail -> run linting, add changes, commit, push -> see if pipeline passes

> [!note]
> If a CI workflow fails, you should check the logs to find out where the workflow failed and what was the reason for this failure.

### Testing

This project contains tests for the corresponding apps in the respective packages.
Tests in Django can either be located in a `tests.py` file within a django-app, or you could also have a module named `tests` (essentially a folder with an `__init__.py` file).

> [!TIP]
> The django testrunner will by default discover tests by finding all python files that contain the word `test` in their name, e.g. `test.py`, `test_model.py`, or similar.

Example Structure:

```console
baby-tool-world/src/products
├───management
├───migrations
├───templates
└───tests <-- this is the module
      ├───__init__.py
      ├───test_category_model.py <-- this is a test file
      └───test_product_model.py <-- this is a test file too
```

#### Running tests

To run the tests with the `django testrunner` you can use the following command:

- `python manage.py test`, you need to run this in the folder where `manage.py` lives -> `src`

For more information about testing, refer to the testing documentation in this repository, see [testing documentation](./docs/testing.md)

### Running with a WSGI Server

**WSGI** (Web Server Gateway Interface) is a specification that defines a standard interface between web servers and Python web applications or frameworks.
It acts as a bridge, allowing web servers to communicate with Python applications in a consistent manner.

In Django deployments, WSGI is used to serve the application in a production environment.
It enables the web server (e.g., Gunicorn, uWSGI, or Apache with mod_wsgi) to forward
requests to the Django application and return responses to the client. This ensures that
the application can handle HTTP requests efficiently and reliably in a scalable setup.

> `gunicorn` and `waitress` are similar tools and can be used for the same purpose,
> but sometimes running `gunicorn` on windows results in problems that can be circumvented by using `waitress` instead.
>
> See the following [quote](https://docs.gunicorn.org/en/stable/index.html) from the official gunicorn website:
>> Gunicorn ‘Green Unicorn’ is a Python WSGI HTTP Server for UNIX.

For more information about WSGI and its configuration, see the [wsgi documentation](./docs/wsgi.md).

### Seeding the application with data

This section will guide you through the process of providing an initial seed to the application.

To initially seed the application you can run the management command `seed_db` to fill the database with some categories and testing products.

In order to run that command go to the directory, where your `manage.py` file is stored and run the following command:

```bash
python manage.py seed_db
```

### Containerization

This section should give a brief overview about the containerization of the django app.

> [!NOTE]
> This guide assumes you are using the docker engine, docker desktop, or anything similar.
> For other tools that are compliant with the OCI spec the commands will be slightly different, but more or less the same.

#### Build an image

You can build the container image by running the following command in your terminal:

```bash
# use -t to provide a tag together with the image name
# -> baby-tools-world is the image name, 'local' is the tag
docker build -t baby-tools-world:local .
```

#### Run a container

To start a container based on the image, use the following command in your terminal:

```bash
docker run --rm -it -p 8000:8000 baby-tools-world:local
```

In order to overwrite predefined environment configuration in the app, you can specify an `.env` file by adding the option to the command like below:

```bash
docker run --rm -it -p 8000:8000 --env-file .env baby-tools-world:local
```

#### Run the container on a vserver

1. Copy the example environment file and add the IP address of the vserver to `ALLOWED_HOSTS` in `src/.env`:

    ```bash
    cp example.env src/.env
    ```

2. Run the container in detached mode (in the background) with this file; unlike above, the container isn't removed when it stops:

    ```bash
    docker run -d -p 8000:8000 --env-file src/.env baby-tools-world:local
    ```

3. Open a shell in the running container:

    ```bash
    docker ps                         # get the container ID
    docker exec -it <container-id> sh
    ```

4. Inside the container, fill the database with sample data and create a superuser:

    ```bash
    python manage.py seed_db          # populate sample data
    python manage.py createsuperuser  # create an admin account
    ```
