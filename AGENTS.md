# Firebase Authentication Service — Agent Instructions

## Repository Purpose

This repository provides a reusable Firebase authentication service for Python and Streamlit applications.

## Architecture

- Preserve Clean Architecture boundaries.
- Define external service interfaces through application-layer ports.
- Implement Firebase communication through infrastructure adapters.
- Perform dependency injection in the composition root.
- Keep Streamlit-specific dependencies outside the application and domain layers.

## Authentication Requirements

- Do not persist plaintext passwords.
- Do not log authentication credentials or tokens.
- Preserve established authentication error-handling behavior.
- Do not introduce Firebase Realtime Database dependencies into the authentication service.

## Package Requirements

- Preserve the public package interface.
- Maintain compatibility with the documented Python version.
- Verify that the package can be installed and imported independently.

## Verification

- Run the automated test suite.
- Verify public package imports.
- Verify authentication error handling.
- Verify architectural dependency boundaries.

## Documentation

Maintain consistency between the implementation, README.md, architecture diagrams, and package usage documentation.