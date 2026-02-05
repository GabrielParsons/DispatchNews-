.. _serializers-label:

Serializers
===========

.. automodule:: news.serializers
   :members:
   :undoc-members:
   :show-inheritance:

Overview
--------

Serializers handle data conversion between Django models and JSON for the RESTful API.
All serializers use Django REST Framework's ModelSerializer.

User Serializers
----------------

UserSerializer
~~~~~~~~~~~~~~

.. autoclass:: news.serializers.UserSerializer
   :members:
   :undoc-members:
   :show-inheritance:

Full user representation including relationships.

**Fields:**

* ``id`` (read-only)
* ``username``
* ``email``
* ``role``
* ``subscriptions`` (list of newsletter IDs)

**Usage:**

.. code-block:: python

   from news.serializers import UserSerializer
   from news.models import CustomUser

   user = CustomUser.objects.get(id=1)
   serializer = UserSerializer(user)
   print(serializer.data)
   # {'id': 1, 'username': 'john', 'email': 'john@example.com', ...}

UserListSerializer
~~~~~~~~~~~~~~~~~~

.. autoclass:: news.serializers.UserListSerializer
   :members:
   :undoc-members:
   :show-inheritance:

Lightweight user representation for list views.

**Fields:**

* ``id``
* ``username``
* ``email``
* ``role``

Used in article author fields and list endpoints for performance.

Article Serializers
-------------------

ArticleSerializer
~~~~~~~~~~~~~~~~~

.. autoclass:: news.serializers.ArticleSerializer
   :members:
   :undoc-members:
   :show-inheritance:

Complete article representation.

**Fields:**

* ``id`` (read-only)
* ``title``
* ``content``
* ``author`` (nested UserListSerializer)
* ``publisher`` (nested PublisherSerializer)
* ``is_approved``
* ``created_at`` (read-only)
* ``updated_at`` (read-only)

**Validation:**

* Title must be unique
* Content minimum length: 10 characters
* Author must have Author or Admin role

**Example:**

.. code-block:: python

   serializer = ArticleSerializer(data={
       'title': 'Breaking News',
       'content': 'Full article content here...',
       'publisher': 1
   })
   if serializer.is_valid():
       article = serializer.save(author=request.user)

ArticleListSerializer
~~~~~~~~~~~~~~~~~~~~~

.. autoclass:: news.serializers.ArticleListSerializer
   :members:
   :undoc-members:
   :show-inheritance:

Minimal article data for list views.

**Fields:**

* ``id``
* ``title``
* ``author`` (username only)
* ``created_at``
* ``is_approved``

Optimized for performance in list endpoints.

Newsletter Serializers
----------------------

NewsletterSerializer
~~~~~~~~~~~~~~~~~~~~

.. autoclass:: news.serializers.NewsletterSerializer
   :members:
   :undoc-members:
   :show-inheritance:

Full newsletter representation with relationships.

**Fields:**

* ``id`` (read-only)
* ``name``
* ``description``
* ``frequency``
* ``featured_articles`` (list of article IDs)
* ``subscriber_count`` (read-only, computed field)

**Computed Fields:**

* ``subscriber_count``: Total number of subscribers

**Example:**

.. code-block:: python

   newsletter = Newsletter.objects.get(id=1)
   serializer = NewsletterSerializer(newsletter)
   print(serializer.data['subscriber_count'])  # e.g., 142

NewsletterListSerializer
~~~~~~~~~~~~~~~~~~~~~~~~

.. autoclass:: news.serializers.NewsletterListSerializer
   :members:
   :undoc-members:
   :show-inheritance:

Lightweight newsletter list view.

**Fields:**

* ``id``
* ``name``
* ``description``
* ``frequency``

Publisher Serializers
---------------------

PublisherSerializer
~~~~~~~~~~~~~~~~~~~

.. autoclass:: news.serializers.PublisherSerializer
   :members:
   :undoc-members:
   :show-inheritance:

Publisher representation with related content counts.

**Fields:**

* ``id`` (read-only)
* ``name``
* ``website``
* ``article_count`` (read-only, computed)

**Validation:**

* Name must be unique
* Website must be valid URL format

**Example:**

.. code-block:: python

   serializer = PublisherSerializer(data={
       'name': 'Tech News Daily',
       'website': 'https://technewsdaily.com'
   })
   if serializer.is_valid():
       publisher = serializer.save()

Custom Validation
-----------------

Role Validation
~~~~~~~~~~~~~~~

ArticleSerializer includes custom validation to ensure only Authors and Admins can create articles:

.. code-block:: python

   def validate_author(self, value):
       if value.role not in ['Author', 'Admin']:
           raise ValidationError("Only Authors and Admins can create articles")
       return value

Newsletter Validation
~~~~~~~~~~~~~~~~~~~~~

Prevents non-Reader users from subscribing to newsletters:

.. code-block:: python

   def validate(self, data):
       user = self.context['request'].user
       if user.role != 'Reader' and data.get('subscriptions'):
           raise ValidationError("Only Readers can subscribe to newsletters")
       return data

Nested Serializers
------------------

Many serializers use nested representations for related objects:

**Read Operations:**
  Use full nested serializers (e.g., UserListSerializer in ArticleSerializer)

**Write Operations:**
  Accept primary keys and resolve to objects

Example:

.. code-block:: json

   // POST /api/articles/
   {
     "title": "New Article",
     "content": "Content...",
     "publisher": 1  // Publisher ID
   }

   // Response includes nested data:
   {
     "id": 5,
     "title": "New Article",
     "content": "Content...",
     "publisher": {
       "id": 1,
       "name": "Tech News",
       "website": "https://technews.com"
     },
     ...
   }

Performance Considerations
--------------------------

List Serializers
~~~~~~~~~~~~~~~~

Use lightweight list serializers (``*ListSerializer``) to reduce data transfer:

* Exclude large text fields
* Minimize nested relationships
* Include only essential fields

**ArticleListSerializer vs ArticleSerializer:**

* List: ~200 bytes per article
* Detail: ~2KB per article

Query Optimization
~~~~~~~~~~~~~~~~~~

Serializers work with prefetched querysets:

.. code-block:: python

   # In ViewSet
   queryset = Article.objects.select_related('author', 'publisher')
                              .prefetch_related('featured_in')

This prevents N+1 query problems when serializing related objects.
