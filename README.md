# DASS Assignment 2

Name: Jainam Modi  
Roll no: 2024101057

Git repository: (https://github.com/jainam0210/DASS_Assignment_2)

OneDrive Link: https://iiithydstudents-my.sharepoint.com/:f:/g/personal/jainam_modi_students_iiit_ac_in/IgD9Yvn7IwyxTLoiXvDMwwlzATMdTS45-65I7cTfBqP92M8?e=fHtAWo

## Project Structure

At a high level, each task has its own folder with the following conventions:

- `code/`: implementation / application source
- `tests/`: pytest-based automated tests
- `diagrams/`: diagrams (if any)
- `report.pdf` / `report.md`: task report(s)

Repository tree (relevant parts):

```text
.
├── README.md
├── blackbox/
│   ├── report.pdf
│   └── tests/
│       ├── test_iteration_1_admin_users_carts.py
│       ├── test_iteration_2_admin_orders_products.py
│       ├── test_iteration_3_admin_coupons_tickets_addresses.py
│       ├── test_iteration_4_profile_api.py
│       ├── test_iteration_5_addresses_api.py
│       ├── test_iteration_6_products_api.py
│       ├── test_iteration_7_cart_api.py
│       ├── test_iteration_8_coupons_api.py
│       ├── test_iteration_9_checkout_api.py
│       ├── test_iteration_10_wallet_api.py
│       ├── test_iteration_11_loyalty_api.py
│       ├── test_iteration_12_orders_api.py
│       ├── test_iteration_13_reviews_api.py
│       └── test_iteration_14_support_tickets_api.py
├── integration/
│   ├── report.pdf
│   ├── code/
│   │   ├── main.py
│   │   ├── registration.py
│   │   ├── crew_management.py
│   │   ├── inventory.py
│   │   ├── mission_planning.py
│   │   ├── race_management.py
│   │   ├── results.py
│   │   ├── sponsorships.py
│   │   ├── garage_upgrades.py
│   │   └── report.md
│   ├── diagrams/
│   └── tests/
│       ├── conftest.py
│       ├── integration_helpers.py
│       ├── test_integration.py
│       ├── test_end_to_end_workflows.py
│       ├── test_race_entry_scenarios.py
│       ├── test_results_inventory_cashflow.py
│       ├── test_mission_role_integration.py
│       ├── test_garage_upgrades_inventory_integration.py
│       └── test_sponsorship_inventory_integration.py
└── whitebox/
    ├── report.pdf
    ├── code/
    │   ├── main.py
    │   ├── README.md
    │   └── moneypoly/
    │       ├── bank.py
    │       ├── board.py
    │       ├── cards.py
    │       ├── config.py
    │       ├── dice.py
    │       ├── game.py
    │       ├── player.py
    │       ├── property.py
    │       └── ui.py
    ├── diagrams/
    └── tests/
        ├── conftest.py
        └── test_moneypoly.py
```

## Task 1 (Whitebox Testing / MoneyPoly)

### Run Task 1 code

From the repository root:

- `python3 whitebox/code/main.py`

### Run Task 1 tests

From the repository root:

- `pytest whitebox/tests/`

## Task 2 (Integration Testing / Street Race Manager)

### Run Task 2 code (Interactive CLI)

From the repository root:

- `python3 integration/code/main.py`

### Run Task 2 tests

From the repository root:

- `pytest integration/tests/`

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