Installation Guide
==================

Prerequisites
-------------

* Python 3.9+
* MariaDB 12.1.2+ or MySQL 8.0+
* pip (Python package manager)

Setup Steps
-----------

1. **Clone the Repository**

   .. code-block:: bash

      git clone <repository-url>
      cd News_App_Project

2. **Create Virtual Environment**

   .. code-block:: bash

      python3 -m venv venv
      source venv/bin/activate  # On Windows: venv\Scripts\activate

3. **Install Dependencies**

   .. code-block:: bash

      pip install -r requirements.txt

4. **Configure Database**

   Create a MariaDB database and update ``news_project/settings.py``:

   .. code-block:: python

      DATABASES = {
          'default': {
              'ENGINE': 'django.db.backends.mysql',
              'NAME': 'news_app_db',
              'USER': 'your_username',
              'PASSWORD': 'your_password',
              'HOST': '127.0.0.1',
              'PORT': '3306',
              'OPTIONS': {
                  'charset': 'utf8mb4',
              },
          }
      }

5. **Run Migrations**

   .. code-block:: bash

      python manage.py migrate

6. **Create Superuser**

   .. code-block:: bash

      python manage.py createsuperuser

7. **Setup User Groups**

   .. code-block:: bash

      python manage.py setup_groups

8. **Run Development Server**

   .. code-block:: bash

      python manage.py runserver

   Visit http://127.0.0.1:8000/ to access the application.

Configuration
-------------

Environment Variables
~~~~~~~~~~~~~~~~~~~~~

Create a ``.env`` file in the project root:

.. code-block:: bash

   SECRET_KEY=your-secret-key-here
   DEBUG=True
   DATABASE_NAME=news_app_db
   DATABASE_USER=your_username
   DATABASE_PASSWORD=your_password
   DATABASE_HOST=127.0.0.1
   DATABASE_PORT=3306

Optional: API Testing
~~~~~~~~~~~~~~~~~~~~~

For API access, obtain a JWT token:

.. code-block:: bash

   curl -X POST http://127.0.0.1:8000/api/token/ \
     -H "Content-Type: application/json" \
     -d '{"username": "your_username", "password": "your_password"}'

Use the returned access token in API requests:

.. code-block:: bash

   curl http://127.0.0.1:8000/api/articles/ \
     -H "Authorization: Bearer <your_access_token>"
