.. _permissions-label:

Permissions
===========

.. automodule:: news.permissions
   :members:
   :undoc-members:
   :show-inheritance:

Overview
--------

The News App implements role-based access control (RBAC) using custom Django REST Framework
permission classes. All API endpoints enforce permissions based on user roles.

Permission Classes
------------------

IsAuthorOrAdmin
~~~~~~~~~~~~~~~

.. autoclass:: news.permissions.IsAuthorOrAdmin
   :members:
   :undoc-members:
   :show-inheritance:

Grants permission to users with Author or Admin roles.

**Usage:**

Applied to article creation and editing endpoints.

**Logic:**

* Authenticated users only
* User role must be "Author" or "Admin"
* Returns ``True`` if authorized, ``False`` otherwise

**Example:**

.. code-block:: python

   class ArticleViewSet(viewsets.ModelViewSet):
       permission_classes = [IsAuthorOrAdmin]
       
       def create(self, request):
           # Only Authors and Admins reach here
           ...

IsEditorOrAdmin
~~~~~~~~~~~~~~~

.. autoclass:: news.permissions.IsEditorOrAdmin
   :members:
   :undoc-members:
   :show-inheritance:

Grants permission to Editors and Admins.

**Usage:**

Applied to article approval and newsletter management.

**Authorization:**

* Must be authenticated
* Role must be "Editor" or "Admin"

**Example:**

.. code-block:: python

   class NewsletterViewSet(viewsets.ModelViewSet):
       permission_classes = [IsEditorOrAdmin]
       
       def update(self, request, pk=None):
           # Only Editors and Admins can modify newsletters
           ...

IsReaderOnly
~~~~~~~~~~~~

.. autoclass:: news.permissions.IsReaderOnly
   :members:
   :undoc-members:
   :show-inheritance:

Restricts access to Reader role only.

**Usage:**

Applied to newsletter subscription endpoints.

**Validation:**

* User must be authenticated
* Role must be "Reader"
* Non-readers receive 403 Forbidden

**Example:**

.. code-block:: python

   @action(detail=True, methods=['post'], permission_classes=[IsReaderOnly])
   def subscribe(self, request, pk=None):
       # Only Readers can subscribe to newsletters
       newsletter = self.get_object()
       request.user.subscriptions.add(newsletter)
       return Response({'status': 'subscribed'})

IsOwnerOrAdmin
~~~~~~~~~~~~~~

.. autoclass:: news.permissions.IsOwnerOrAdmin
   :members:
   :undoc-members:
   :show-inheritance:

Object-level permission for resource owners and admins.

**Usage:**

Applied to article editing/deletion (author can edit their own articles).

**Authorization Logic:**

* Safe methods (GET, HEAD, OPTIONS): Always allowed
* Write methods (POST, PUT, PATCH, DELETE):
  
  * Admin role: Always allowed
  * Other roles: Only if user owns the object

**Example:**

.. code-block:: python

   class ArticleViewSet(viewsets.ModelViewSet):
       permission_classes = [IsOwnerOrAdmin]
       
       def update(self, request, pk=None):
           # Article author or Admin can update
           article = self.get_object()
           # Permission check happens automatically
           ...

Permission Hierarchy
--------------------

Role hierarchy from highest to lowest privilege:

1. **Admin**
   
   * Full system access
   * Can perform all actions
   * Bypasses most permission checks

2. **Editor**
   
   * Approve/reject articles
   * Manage newsletters
   * Edit published content

3. **Author**
   
   * Create articles
   * Edit own articles
   * Cannot approve own work

4. **Reader**
   
   * View published content
   * Subscribe to newsletters
   * No write access to articles

Permission Matrix
-----------------

.. list-table::
   :header-rows: 1
   :widths: 30 15 15 15 15

   * - Action
     - Reader
     - Author
     - Editor
     - Admin
   * - View Articles
     - ✓
     - ✓
     - ✓
     - ✓
   * - Create Article
     - ✗
     - ✓
     - ✓
     - ✓
   * - Edit Own Article
     - ✗
     - ✓
     - ✓
     - ✓
   * - Edit Any Article
     - ✗
     - ✗
     - ✓
     - ✓
   * - Approve Article
     - ✗
     - ✗
     - ✓
     - ✓
   * - Delete Article
     - ✗
     - Own Only
     - ✓
     - ✓
   * - Subscribe Newsletter
     - ✓
     - ✗
     - ✗
     - ✗
   * - Create Newsletter
     - ✗
     - ✗
     - ✓
     - ✓
   * - Manage Users
     - ✗
     - ✗
     - ✗
     - ✓

Implementation Examples
-----------------------

ViewSet with Multiple Permissions
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   class ArticleViewSet(viewsets.ModelViewSet):
       queryset = Article.objects.all()
       serializer_class = ArticleSerializer
       
       def get_permissions(self):
           if self.action in ['create', 'update', 'partial_update']:
               return [IsAuthorOrAdmin()]
           elif self.action == 'destroy':
               return [IsOwnerOrAdmin()]
           return [permissions.IsAuthenticatedOrReadOnly()]

Custom Action Permissions
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: python

   class NewsletterViewSet(viewsets.ModelViewSet):
       
       @action(detail=True, methods=['post'], 
               permission_classes=[IsReaderOnly])
       def subscribe(self, request, pk=None):
           newsletter = self.get_object()
           request.user.subscriptions.add(newsletter)
           return Response({'status': 'subscribed'})
       
       @action(detail=True, methods=['post'],
               permission_classes=[IsEditorOrAdmin])
       def publish(self, request, pk=None):
           newsletter = self.get_object()
           newsletter.is_published = True
           newsletter.save()
           return Response({'status': 'published'})

Combining Permissions
~~~~~~~~~~~~~~~~~~~~~

Use multiple permission classes for complex requirements:

.. code-block:: python

   from rest_framework.permissions import IsAuthenticated
   
   class ArticleViewSet(viewsets.ModelViewSet):
       permission_classes = [IsAuthenticated, IsAuthorOrAdmin]
       
       # User must be both authenticated AND an author/admin

Error Handling
--------------

Permission Denied Response
~~~~~~~~~~~~~~~~~~~~~~~~~~

When permission check fails, DRF returns:

.. code-block:: json

   {
     "detail": "You do not have permission to perform this action."
   }

HTTP Status: ``403 Forbidden``

Unauthenticated Response
~~~~~~~~~~~~~~~~~~~~~~~~~

When authentication is required but not provided:

.. code-block:: json

   {
     "detail": "Authentication credentials were not provided."
   }

HTTP Status: ``401 Unauthorized``

Testing Permissions
-------------------

Example test cases:

.. code-block:: python

   def test_author_can_create_article(self):
       self.client.force_authenticate(user=self.author_user)
       response = self.client.post('/api/articles/', {
           'title': 'Test Article',
           'content': 'Test content...'
       })
       self.assertEqual(response.status_code, 201)
   
   def test_reader_cannot_create_article(self):
       self.client.force_authenticate(user=self.reader_user)
       response = self.client.post('/api/articles/', {
           'title': 'Test Article',
           'content': 'Test content...'
       })
       self.assertEqual(response.status_code, 403)

Best Practices
--------------

1. **Always specify permissions** - Never leave endpoints without permission classes
2. **Use least privilege** - Grant minimum necessary permissions
3. **Test all roles** - Verify each role's access is correct
4. **Object-level checks** - Use ``IsOwnerOrAdmin`` for resource ownership
5. **Fail securely** - Default to denying access when in doubt
