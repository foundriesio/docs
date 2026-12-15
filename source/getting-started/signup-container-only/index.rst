.. _gs-signup-co:

Accessing Your Factory
======================

.. important::

   The FoundriesFactory™ Platform is in maintenance mode.
   Foundries.io™ no longer supports the creation of new Factories,
   container-only Factories included.
   Creating a Qualcomm® ID is still possible, but it no longer grants access to a Factory:
   Factory access is restricted to existing customers.

Sign-in has migrated to `Qualcomm ID <login-changes_>`_.
If you are an existing customer, sign in at `app.foundries.io <https://app.foundries.io>`_ with your
Qualcomm ID to reach your container-only :term:`Factory` and continue working with it.
Your existing Factories, their :term:`Target`\s, and their registered devices remain available to you.

.. _login-changes: https://www.foundries.io/insights/blog/app-foundries-io-login-changes/

.. note::

   If you are an existing customer and cannot access your Factory, open a ticket with
   `Foundries.io support <https://www.foundries.io/contact/>`_.

Factory Creation
================

:ref:`ref-factory` is the start of your embedded OS, tailored specifically for your product.
Because the platform is in maintenance mode, the **Create Factory** wizard is no longer offered,
and no new container-only Factory can be requested.

The Initial Target
##################

A newly created Factory showed an initial :term:`Target` with no applications.
In an existing Factory, a Target is a reference to the specific version of applications.
When developers push code, FoundriesFactory produces a new Target.
Registered devices then update and install Targets.

.. figure:: /_static/getting-started/signup/build.png
   :width: 900
   :align: center
   :alt: Targets view showing prebuilt target

   FoundriesFactory Targets
