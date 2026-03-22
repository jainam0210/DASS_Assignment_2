# DASS Assignment 2

Name: Jainam Modi  
Roll no: 2024101057

Git repository: (https://github.com/jainam0210/DASS_Assignment_2)

## Task 1 (Whitebox Testing / MoneyPoly)

### Run Task 1 code

From the repository root:

- `python3 whitebox/code/main.py`

### Run Task 1 tests

From the repository root:

- `pytest whitebox/tests/`

## Task 3 (QuickCart Blackbox Testing)

### Run the QuickCart server (Docker)

1. Make sure to install [Docker/Docker Desktop](https://www.docker.com/products/docker-desktop/)
2. Load the docker image
	 - In this repository the tar is named `quickcart_image_x86.tar`:
		 - `docker load -i quickcart_image_x86.tar`
3. Run the server
	 - `docker run -p 8080:8080 quickcart`

The server should be available at `http://localhost:8080`.

### Run Task 3 tests

From the repository root:

- `pytest blackbox/tests/`