.. _api-label:

RESTful API
===========

.. automodule:: news.api_views
   :members:
   :undoc-members:
   :show-inheritance:

Overview
--------

The News App provides a comprehensive RESTful API built with Django REST Framework.
All endpoints require JWT authentication.

Base URL: ``http://127.0.0.1:8000/api/``

Authentication
--------------

Token Endpoints
~~~~~~~~~~~~~~~

**Obtain Token:**

.. code-block:: http

   POST /api/token/
   Content-Type: application/json

   {
     "username": "your_username",
     "password": "your_password"
   }

**Response:**

.. code-block:: json

   {
     "access": "eyJ0eXAiOiJKV1QiLC...",
     "refresh": "eyJ0eXAiOiJKV1QiLC..."
   }

**Refresh Token:**

.. code-block:: http

   POST /api/token/refresh/
   Content-Type: application/json

   {
     "refresh": "eyJ0eXAiOiJKV1QiLC..."
   }

All subsequent requests must include the access token:

.. code-block:: http

   Authorization: Bearer <access_token>

ViewSets
--------

UserViewSet
~~~~~~~~~~~

.. autoclass:: news.api_views.UserViewSet
   :members:
   :undoc-members:
   :show-inheritance:

**Endpoints:**

* ``GET /api/users/`` - List all users (Admin only)
* ``GET /api/users/{id}/`` - User detail
* ``POST /api/users/`` - Create user (Admin only)
* ``PUT /api/users/{id}/`` - Update user (Admin only)
* ``DELETE /api/users/{id}/`` - Delete user (Admin only)

**Permissions:** IsAdminUser for write operations

ArticleViewSet
~~~~~~~~~~~~~~

.. autoclass:: news.api_views.ArticleViewSet
   :members:
   :undoc-members:
   :show-inheritance:

**Endpoints:**

* ``GET /api/articles/`` - List approved articles (public)
* ``GET /api/articles/{id}/`` - Article detail
* ``POST /api/articles/`` - Create article (Authors/Admins)
* ``PUT /api/articles/{id}/`` - Update article (Author/Admin)
* ``PATCH /api/articles/{id}/`` - Partial update
* ``DELETE /api/articles/{id}/`` - Delete article (Author/Admin)

**Permissions:** IsAuthorOrAdmin for create/edit/delete

**Example Request:**

.. code-block:: bash

   curl -X POST http://127.0.0.1:8000/api/articles/ \
     -H "Authorization: Bearer <token>" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "Breaking News",
       "content": "Full article content...",
       "publisher": 1
     }'

NewsletterViewSet
~~~~~~~~~~~~~~~~~

.. autoclass:: news.api_views.NewsletterViewSet
   :members:
   :undoc-members:
   :show-inheritance:

**Endpoints:**

* ``GET /api/newsletters/`` - List newsletters
* ``GET /api/newsletters/{id}/`` - Newsletter detail
* ``POST /api/newsletters/`` - Create newsletter (Editor/Admin)
* ``PUT /api/newsletters/{id}/`` - Update newsletter (Editor/Admin)
* ``DELETE /api/newsletters/{id}/`` - Delete newsletter (Editor/Admin)
* ``POST /api/newsletters/{id}/subscribe/`` - Subscribe (Readers)
* ``POST /api/newsletters/{id}/unsubscribe/`` - Unsubscribe (Readers)

**Custom Actions:**

.. automethod:: news.api_views.NewsletterViewSet.subscribe

.. automethod:: news.api_views.NewsletterViewSet.unsubscribe

**Example Subscribe:**

.. code-block:: bash

   curl -X POST http://127.0.0.1:8000/api/newsletters/1/subscribe/ \
     -H "Authorization: Bearer <token>"

PublisherViewSet
~~~~~~~~~~~~~~~~

.. autoclass:: news.api_views.PublisherViewSet
   :members:
   :undoc-members:
   :show-inheritance:

**Endpoints:**

* ``GET /api/publishers/`` - List publishers
* ``GET /api/publishers/{id}/`` - Publisher detail
* ``POST /api/publishers/`` - Create publisher (Admin only)
* ``PUT /api/publishers/{id}/`` - Update publisher (Admin only)
* ``DELETE /api/publishers/{id}/`` - Delete publisher (Admin only)

Response Format
---------------

Success Response
~~~~~~~~~~~~~~~~

.. code-block:: json

   {
     "id": 1,
     "title": "Article Title",
     "content": "Article content...",
     "author": 2,
     "publisher": 1,
     "is_approved": true,
     "created_at": "2026-02-05T10:30:00Z",
     "updated_at": "2026-02-05T10:30:00Z"
   }

List Response
~~~~~~~~~~~~~

.. code-block:: json

   {
     "count": 25,
     "next": "http://127.0.0.1:8000/api/articles/?page=2",
     "previous": null,
     "results": [
       {
         "id": 1,
         "title": "Article 1",
         ...
       },
       ...
     ]
   }

Error Response
~~~~~~~~~~~~~~

.. code-block:: json

   {
     "detail": "Authentication credentials were not provided."
   }

Pagination
----------

List endpoints support pagination:

* Default page size: 10 items
* Query parameters:

  * ``page``: Page number
  * ``page_size``: Items per page (max 100)

Example:

.. code-block:: bash

   curl http://127.0.0.1:8000/api/articles/?page=2&page_size=20 \
     -H "Authorization: Bearer <token>"

Filtering
---------

Articles can be filtered:

* ``?author=<user_id>`` - Articles by specific author
* ``?publisher=<publisher_id>`` - Articles from publisher
* ``?is_approved=true`` - Only approved articles

Example:

.. code-block:: bash

   curl "http://127.0.0.1:8000/api/articles/?author=5&is_approved=true" \
     -H "Authorization: Bearer <token>"

Error Codes
-----------

* ``200 OK`` - Successful GET
* ``201 Created`` - Successful POST
* ``204 No Content`` - Successful DELETE
* ``400 Bad Request`` - Invalid data
* ``401 Unauthorized`` - Missing/invalid authentication
* ``403 Forbidden`` - Insufficient permissions
* ``404 Not Found`` - Resource doesn't exist
* ``500 Internal Server Error`` - Server error
