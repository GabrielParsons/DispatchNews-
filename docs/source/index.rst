.. News App Project documentation master file, created by
   sphinx-quickstart on Thu Feb  5 15:36:15 2026.
   You can adapt this file completely to your liking, but it should at least
   contain the root `toctree` directive.

Welcome to News App Project Documentation
==========================================

A comprehensive Django-based news application with role-based access control,
RESTful API, and content management features.

Features
--------

* **Role-Based Access Control**: Four user roles (Admin, Author, Editor, Reader)
* **Article Management**: Create, edit, approve, and publish articles
* **Newsletter System**: Curated newsletters with subscriber management
* **RESTful API**: Full API access with JWT authentication
* **Publisher Integration**: Multi-publisher support with relationships

Quick Links
-----------

* :ref:`models-label` - Database models and data structures
* :ref:`views-label` - Web interface views and forms
* :ref:`api-label` - RESTful API endpoints
* :ref:`permissions-label` - Access control and authorization

User Guide
----------

.. toctree::
   :maxdepth: 2
   :caption: Getting Started:

   installation
   usage

API Reference
-------------

.. toctree::
   :maxdepth: 2
   :caption: Code Documentation:

   modules/models
   modules/views
   modules/api_views
   modules/serializers
   modules/permissions
   modules/signals

Indices and tables
==================

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
