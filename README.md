# Travel & Relax 

Project for the management of online hotel booking written on Django.


### Installing using GitHub

- Python3 must be already installed

```shell
git clone https://github.com/Viktor-Beniukh/travel-and-relax.git
cd travel-and-relax
python3 -m venv venv
source venv/bin/activate (for Linux or macOS) or venv\Scripts\activate (for Windows)
pip install uv
uv sync
python manage.py migrate
python manage.py runserver   
```

You need to create a directory `cache` for caching of the project in the development environment.

You need to create `.env.prod` file and add there the variables with your according values 
to run the project into docker (e.g. `.env.prod.sample`):

- `SECRET_KEY`: this is Django Secret Key - by default is set automatically when you create a Django project.
                You can generate a new key, if you want, by following the link: `https://djecrety.ir`;
- `DJANGO_ENV=production`;
- `DJANGO_ALLOWED_HOSTS`: list of allowed hosts in production;

/* DATABASE (PostgreSQL) */
- `POSTGRES_DB`: this is databases name;
- `POSTGRES_USER`: this is username for databases;
- `POSTGRES_PASSWORD`: this is username password for databases;
- `POSTGRES_HOST`: this is host name for databases;
- `POSTGRES_PORT`: this is port for databases;

/* Django */
- `DB_NAME`: this is databases name;
- `DB_USER`: this is username for databases;
- `DB_PASSWORD`: this is username password for databases;
- `DB_HOST`: this is host name for databases;
- `DB_PORT`: this is port for databases;

- `REDIS_SERVER_URL`: this is the url of redis server (use for caching);
- `CELERY_BROKER_URL`: this is the url of redis server (use for celery tasks);
- `CELERY_RESULT_BACKEND`: this is the url of redis server (use for saving results of celery tasks);

- `STRIPE_PUBLISHABLE_KEY` & `STRIPE_SECRET_KEY`: your keys received after registration on the Stripe website.
- `STRIPE_WEBHOOK_SECRET`: your keys received after run Stripe server (`docker logs <stripe_container_name>`).

- `DEFAULT_FROM_EMAIL`: this is email of sender;
- `EMAIL_PORT`: this is port of maildev smtp server;
- `EMAIL_HOST`: this is maildev smtp server;
- `EMAIL_RECIPIENT`: this is email of admin(recipient)

- `TZ`: time zone for maildev server (your region);
- `MAILDEV_SMTP_PORT`: maildev smtp port;
- `MAILDEV_WEB_PORT`: maildev web port;

- `HOME_URL`: root url to use in email;


To check functionality of the project without docker (locally), you need to create `.env` file 
and add there the variables with your according values (e.g. `.env.sample`):
(`WARNING`: Redis and Maildev services into docker - `docker compose up -d`)

- `SECRET_KEY`: this is Django Secret Key - by default is set automatically when you create a Django project.
                You can generate a new key, if you want, by following the link: `https://djecrety.ir`;
- `DJANGO_ENV=development`;

- `REDIS_SERVER_URL`: this is the url of redis server (use for caching);
- `CELERY_BROKER_URL`: this is the url of redis server (use for celery tasks);
- `CELERY_RESULT_BACKEND`: this is the url of redis server (use for saving results of celery tasks);

- `STRIPE_PUBLISHABLE_KEY` & `STRIPE_SECRET_KEY`: your keys received after registration on the Stripe website.
- `STRIPE_WEBHOOK_SECRET`: your keys received after run Stripe server 
                           (Terminal: `stripe listen --forward-to http://localhost:8000/payments/webhook/stripe`)

- `DEFAULT_FROM_EMAIL`: this is email of sender;
- `EMAIL_RECIPIENT`: this is email of admin(recipient);

- `TZ`: time zone for maildev server (your region);
- `MAILDEV_SMTP_PORT`: maildev smtp port;
- `MAILDEV_WEB_PORT`: maildev web port;

- `HOME_URL`: root url to use in email;

- Optional: you can add a variable called `LOG_LEVEL` to `.env` and `.env.prod` files, if you want to change a level of logging


## Run with docker

Docker should be installed

- Create docker image: `docker-compose -f docker-compose.prod.yml build`
- Run docker app: `docker-compose -f docker-compose.prod.yml up` or `docker-compose -f docker-compose.prod.yml up -d` (to work in this terminal)



## Features

- Powerful admin panel for advanced managing;
- CRM for admin;
- Managing destinations, hotels, rooms, reviews, blog, booking, payment, users directly from website;
- Creating, updating, deleting destinations, hotels, rooms, pricing on the website (only admin - crm);
- There is an opportunity to leave reviews (for authenticated users);
- There is an opportunity to create posts and leave comments (for authenticated users);

- Creating and monitoring periodic task using celery, celery-beat and flower(optional) (only admin);
- Registration and authorisation of users, creating and updating user profiles;
- Changing and reset user password.
    
  
### How to create superuser

- Run `docker-compose up` command, and check with `docker ps`, that services are up and running;
- Create new admin user. Enter container `docker exec -it <container_name> bash`, and create in from there;

## Automatic testing and automatic deployment

For automatic testing on GitHub, using GitHub Actions, you need to add some data to Secrets variables with corresponding values: 

- `SECRET_KEY`: this is Django Secret Key from file `.env` to variable `SECRET_KEY` (is used for development and testing);
