# PulseDesk — IT Helpdesk Automation Lab

## What Is This Project?

PulseDesk is a small IT automation system that simulates how a company helpdesk monitors computers and servers.

It automatically:

* checks system health
* watches disk usage and CPU load
* creates IT tickets when problems appear
* stores incidents in a database
* shows everything on a web dashboard

This project is designed to demonstrate IT operations, system monitoring, and automation scripting skills used in real enterprise environments.

## Why This Project Matters

Companies want IT engineers who can:

* detect issues early
* automate routine tasks
* reduce downtime
* monitor infrastructure
* respond to incidents

PulseDesk shows all of those skills in one place.

## Features

* Web dashboard showing system health
* Automatic ticket creation for high disk or CPU usage
* Manual ticket creation for testing
* Ticket status tracking (OPEN / CLOSED)
* SQLite database for persistence
* Configurable alert thresholds
* Background monitoring service


## Requirements

You need:

* Python 3.9 or higher
* pip
* Virtual environment support
* VS Code or any terminal
* Internet connection for installing Flask

Works on macOS, Windows, and Linux.

## How to Run

### 1) Open the folder in VS Code

### 2) Create a virtual environment

python3 -m venv .venv


Activate it:

Mac/Linux:

source .venv/bin/activate


Windows:

.venv\Scripts\activate


### 3) Install dependencies

pip install -r requirements.txt


### 4) Run the app

python app.py




### 5) Open in browser

Go to:

http://127.0.0.1:5050


## Advantages of This Project

* Shows real IT monitoring logic
* Demonstrates automation using Python
* Uses databases for ticket tracking
* Mimics enterprise helpdesk systems
* Easy to extend with new checks
* Works locally without cloud setup
