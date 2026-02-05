.. _models-label:

Data Models
===========

.. automodule:: news.models
   :members:
   :undoc-members:
   :show-inheritance:

CustomUser Model
----------------

.. autoclass:: news.models.CustomUser
   :members:
   :undoc-members:
   :show-inheritance:

The CustomUser model extends Django's AbstractUser to add role-based functionality.

**Key Fields:**

* ``role``: User's role (Admin, Author, Editor, Reader)
* ``subscriptions``: Many-to-many relationship with newsletters

**Methods:**

* ``clean()``: Validates that non-Reader users cannot have newsletter subscriptions

Publisher Model
---------------

.. autoclass:: news.models.Publisher
   :members:
   :undoc-members:
   :show-inheritance:

Represents news publishers/organizations.

**Key Fields:**

* ``name``: Publisher name (unique)
* ``website``: Publisher website URL

**Relationships:**

* One-to-many with Articles
* Many-to-many with CustomUser (authors can work for multiple publishers)

Article Model
-------------

.. autoclass:: news.models.Article
   :members:
   :undoc-members:
   :show-inheritance:

Core content model for news articles.

**Key Fields:**

* ``title``: Article title
* ``content``: Full article text
* ``author``: ForeignKey to CustomUser (author role)
* ``publisher``: ForeignKey to Publisher (optional)
* ``is_approved``: Boolean flag for editor approval
* ``created_at``: Auto-generated timestamp
* ``updated_at``: Auto-updated timestamp

**Methods:**

* ``save()``: Custom validation to ensure non-Reader authors

Newsletter Model
----------------

.. autoclass:: news.models.Newsletter
   :members:
   :undoc-members:
   :show-inheritance:

Newsletter publication management.

**Key Fields:**

* ``name``: Newsletter name (unique)
* ``description``: Newsletter description
* ``frequency``: Publication frequency (Daily, Weekly, Monthly)
* ``featured_articles``: Many-to-many with Article

**Relationships:**

* Many-to-many with CustomUser (subscribers)
* Many-to-many with Article (featured content)

Model Relationships
-------------------

.. graphviz::

   digraph models {
      node [shape=box];
      
      CustomUser -> Article [label="author"];
      CustomUser -> Newsletter [label="subscriptions"];
      CustomUser -> Publisher [label="publishers"];
      Publisher -> Article [label="articles"];
      Newsletter -> Article [label="featured_articles"];
   }

Database Schema
---------------

The application uses MariaDB with the following key characteristics:

* UTF-8 encoding for international content support
* Indexed foreign keys for query performance
* Timestamp fields for audit trails
* Many-to-many relationships via Django-managed junction tables
