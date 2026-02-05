# News App Project Documentation

This directory contains comprehensive Sphinx-generated documentation for the Django News Application.

## Viewing the Documentation

### Option 1: Open HTML in Browser

The documentation has been built as static HTML files. To view:

```bash
open build/index.html
```

Or navigate to `docs/build/index.html` in your file browser and open it.

### Option 2: Rebuild Documentation

If you make changes to the code or documentation source files:

```bash
cd docs
/Users/gabeparsons/Library/Python/3.9/bin/sphinx-build -b html source build
```

Then open `build/index.html` in your browser.

## Documentation Structure

```
docs/
├── source/              # Documentation source files (.rst)
│   ├── index.rst       # Main documentation page
│   ├── installation.rst # Installation guide
│   ├── usage.rst       # Usage guide
│   ├── conf.py         # Sphinx configuration
│   └── modules/        # API reference documentation
│       ├── models.rst
│       ├── views.rst
│       ├── api_views.rst
│       ├── serializers.rst
│       ├── permissions.rst
│       └── signals.rst
└── build/              # Generated HTML documentation
    └── index.html      # Start here!
```

## What's Documented

### User Guides
- **Installation**: Complete setup instructions including database configuration
- **Usage**: How to use the web interface and API

### API Reference
- **Models**: Database models (CustomUser, Article, Newsletter, Publisher)
- **Views**: Web interface views and forms
- **API Views**: RESTful API endpoints with examples
- **Serializers**: Data serialization for API
- **Permissions**: Role-based access control
- **Signals**: Post-approval notifications

## Features

- 🎨 **Read the Docs Theme**: Professional, responsive design
- 📖 **Auto-Generated**: API documentation from docstrings
- 🔍 **Searchable**: Full-text search functionality
- 💻 **Code Examples**: Practical usage examples throughout
- 🔗 **Cross-Referenced**: Easy navigation between related topics

## Making Changes

1. Edit `.rst` files in `source/` directory
2. Rebuild with: `/Users/gabeparsons/Library/Python/3.9/bin/sphinx-build -b html source build`
3. Refresh browser to see changes

## Requirements

- Sphinx 7.4.7+
- sphinx-rtd-theme 3.1.0+
- Django project must be importable (for autodoc)

These are already installed in your Python environment.
