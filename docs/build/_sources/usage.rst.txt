Usage Guide
===========

User Roles
----------

The News App has four distinct user roles:

**Admin**
   Full system access including user management, article approval, and system configuration.

**Author**
   Can create and edit articles. Articles require editor approval before publication.

**Editor**
   Can review, edit, and approve articles for publication. Manages content quality.

**Reader**
   Can view published articles and subscribe to newsletters.

Web Interface
-------------

Landing Page
~~~~~~~~~~~~

Visit ``http://127.0.0.1:8000/`` to access the public landing page showing:

* Latest published articles
* Featured newsletters
* Login/Register links

Registration
~~~~~~~~~~~~

1. Click "Register" on the landing page
2. Fill in username, email, and password
3. Select your role (Reader, Author, or Editor)
4. New users start in "Reader" role by default
5. Admins can upgrade roles via Django admin panel

Article Management
~~~~~~~~~~~~~~~~~~

**Creating Articles** (Authors)

1. Log in as Author
2. Navigate to "Create Article"
3. Fill in:
   
   * Title
   * Content
   * Publisher (optional)
   * Featured newsletter (optional)

4. Submit for editor review

**Approving Articles** (Editors)

1. Log in as Editor
2. View "Pending Articles"
3. Review article content
4. Click "Approve" to publish or edit/reject

**Viewing Articles** (All users)

* Public articles visible at ``/articles/``
* Click article title for full content
* Readers can subscribe to newsletters

Newsletter Management
~~~~~~~~~~~~~~~~~~~~~

**Creating Newsletters** (Editors/Admins)

1. Access Django admin panel at ``/admin/``
2. Navigate to "Newsletters"
3. Add new newsletter with:

   * Name
   * Description
   * Publication frequency

4. Assign featured articles

**Subscribing** (Readers)

1. View newsletter list at ``/newsletters/``
2. Click "Subscribe" on desired newsletter
3. Unsubscribe anytime from newsletter detail page

API Usage
---------

Authentication
~~~~~~~~~~~~~~

Obtain JWT token:

.. code-block:: bash

   curl -X POST http://127.0.0.1:8000/api/token/ \
     -H "Content-Type: application/json" \
     -d '{"username": "your_username", "password": "your_password"}'

Response:

.. code-block:: json

   {
     "access": "eyJ0eXAiOiJKV1QiLC...",
     "refresh": "eyJ0eXAiOiJKV1QiLC..."
   }

List Articles
~~~~~~~~~~~~~

.. code-block:: bash

   curl http://127.0.0.1:8000/api/articles/ \
     -H "Authorization: Bearer <access_token>"

Create Article
~~~~~~~~~~~~~~

.. code-block:: bash

   curl -X POST http://127.0.0.1:8000/api/articles/ \
     -H "Authorization: Bearer <access_token>" \
     -H "Content-Type: application/json" \
     -d '{
       "title": "New Article",
       "content": "Article content here...",
       "publisher": 1
     }'

Update Article
~~~~~~~~~~~~~~

.. code-block:: bash

   curl -X PATCH http://127.0.0.1:8000/api/articles/1/ \
     -H "Authorization: Bearer <access_token>" \
     -H "Content-Type: application/json" \
     -d '{"title": "Updated Title"}'

Delete Article
~~~~~~~~~~~~~~

.. code-block:: bash

   curl -X DELETE http://127.0.0.1:8000/api/articles/1/ \
     -H "Authorization: Bearer <access_token>"

List Newsletters
~~~~~~~~~~~~~~~~

.. code-block:: bash

   curl http://127.0.0.1:8000/api/newsletters/ \
     -H "Authorization: Bearer <access_token>"

Admin Panel
-----------

Access the Django admin interface at ``/admin/`` to manage:

* Users and permissions
* Articles and newsletters
* Publishers
* User groups

Common Tasks
------------

Change User Role
~~~~~~~~~~~~~~~~

1. Log in to admin panel
2. Navigate to "Users"
3. Select user to modify
4. Add user to appropriate group:

   * admin_group
   * author_group
   * editor_group
   * reader_group

5. Save changes

Approve Pending Article
~~~~~~~~~~~~~~~~~~~~~~~~

1. View pending articles list
2. Click article to review
3. Use "Approve" button to publish
4. Author receives email notification

Create Sample Data
~~~~~~~~~~~~~~~~~~

Use the included script:

.. code-block:: bash

   python create_sample_data.py

This creates:

* Sample publishers
* Test articles
* Demo newsletters
* Sample users for each role
