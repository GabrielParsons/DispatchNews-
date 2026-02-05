.. _views-label:

Web Views
=========

.. automodule:: news.views
   :members:
   :undoc-members:
   :show-inheritance:

Public Views
------------

Landing Page
~~~~~~~~~~~~

.. autofunction:: news.views.landing_page

The main entry point showing latest articles and featured newsletters.

**URL:** ``/``

**Template:** ``news/landing.html``

**Context:**

* ``latest_articles``: Last 5 approved articles
* ``newsletters``: All active newsletters

Article List
~~~~~~~~~~~~

.. autofunction:: news.views.article_list

Display all approved articles.

**URL:** ``/articles/``

**Template:** ``news/article_list.html``

**Access:** Public (all users)

Article Detail
~~~~~~~~~~~~~~

.. autofunction:: news.views.article_detail

View individual article with full content.

**URL:** ``/articles/<id>/``

**Template:** ``news/article_detail.html``

**Access:** Public (all users)

Authentication Views
--------------------

User Registration
~~~~~~~~~~~~~~~~~

.. autofunction:: news.views.register

User self-registration with role selection.

**URL:** ``/register/``

**Template:** ``news/register.html``

**Form Fields:**

* Username
* Email
* Password
* Confirm Password
* Role (dropdown)

Dashboard
~~~~~~~~~

.. autofunction:: news.views.dashboard

Role-specific user dashboard.

**URL:** ``/dashboard/``

**Template:** ``news/dashboard.html``

**Access:** Authenticated users only

**Context varies by role:**

* **Admin:** System statistics, pending approvals
* **Author:** User's articles, creation link
* **Editor:** Pending articles, approval queue
* **Reader:** Subscribed newsletters, available subscriptions

Article Management
------------------

Create Article
~~~~~~~~~~~~~~

.. autofunction:: news.views.create_article

Authors create new articles.

**URL:** ``/articles/create/``

**Template:** ``news/article_detail.html``

**Access:** Authors and Admins only

**Form:** ``ArticleCreateForm``

Update Article
~~~~~~~~~~~~~~

.. autofunction:: news.views.update_article

Edit existing article.

**URL:** ``/articles/<id>/update/``

**Access:** Article author or Admins

Delete Article
~~~~~~~~~~~~~~

.. autofunction:: news.views.delete_article

Remove article from system.

**URL:** ``/articles/<id>/delete/``

**Template:** ``news/article_confirm_delete.html``

**Access:** Article author or Admins

Approve Article
~~~~~~~~~~~~~~~

.. autofunction:: news.views.approve_article

Editor approval workflow.

**URL:** ``/articles/<id>/approve/``

**Access:** Editors and Admins only

**Actions:**

* Sets ``is_approved=True``
* Sends email notification to author
* Redirects to pending articles list

Pending Articles
~~~~~~~~~~~~~~~~

.. autofunction:: news.views.pending_articles

List articles awaiting approval.

**URL:** ``/pending/``

**Template:** ``news/pending_articles.html``

**Access:** Editors and Admins only

Newsletter Views
----------------

Newsletter List
~~~~~~~~~~~~~~~

.. autofunction:: news.views.newsletter_list

All available newsletters.

**URL:** ``/newsletters/``

**Template:** ``news/newsletter_list.html``

**Access:** All users

Newsletter Detail
~~~~~~~~~~~~~~~~~

.. autofunction:: news.views.newsletter_detail

Individual newsletter with featured articles and subscription option.

**URL:** ``/newsletters/<id>/``

**Template:** ``news/newsletter_detail.html``

**Context:**

* ``newsletter``: Newsletter object
* ``featured_articles``: Associated articles
* ``is_subscribed``: Boolean for current user

Subscribe/Unsubscribe
~~~~~~~~~~~~~~~~~~~~~

.. autofunction:: news.views.subscribe_newsletter

.. autofunction:: news.views.unsubscribe_newsletter

Manage newsletter subscriptions.

**URLs:** 

* ``/newsletters/<id>/subscribe/``
* ``/newsletters/<id>/unsubscribe/``

**Access:** Readers only (enforced by role validation)

Update Newsletter
~~~~~~~~~~~~~~~~~

.. autofunction:: news.views.update_newsletter

Edit newsletter details.

**URL:** ``/newsletters/<id>/update/``

**Access:** Editors and Admins

Delete Newsletter
~~~~~~~~~~~~~~~~~

.. autofunction:: news.views.delete_newsletter

Remove newsletter from system.

**URL:** ``/newsletters/<id>/delete/``

**Template:** ``news/newsletter_confirm_delete.html``

**Access:** Editors and Admins

Access Control
~~~~~~~~~~~~~~

.. autofunction:: news.views.access_denied

Error page for unauthorized access attempts.

**URL:** ``/access-denied/``

**Template:** ``news/access_denied.html``

Forms
-----

ArticleCreateForm
~~~~~~~~~~~~~~~~~

Custom ModelForm for article creation with:

* Title validation
* Content requirements
* Publisher selection
* Featured newsletter assignment

**Fields:**

* ``title`` (CharField)
* ``content`` (TextField)
* ``publisher`` (ModelChoiceField)
* ``featured_in`` (ModelChoiceField)

Permission Decorators
---------------------

Views use Django's built-in decorators:

* ``@login_required``: Ensures user authentication
* ``@user_passes_test``: Role-based access control

Custom test functions:

* ``is_author_or_admin()``
* ``is_editor_or_admin()``
* ``is_reader()``
