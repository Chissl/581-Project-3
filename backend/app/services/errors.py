"""
errors.py
Description: The one error type the business layer raises. main.py turns it into
             a JSON response, so services never need to import FastAPI.
Authors: Group 12 (Will Godderz et al.)
Created: 2026-11-30
"""


class AppError(Exception):
    def __init__(self, message, status=400, field=None):
        super().__init__(message)
        self.message = message
        self.status = status
        self.field = field  # lets the UI put the message under the right input


class NotFound(AppError):
    def __init__(self, message="Not found"):
        super().__init__(message, status=404)


class Unauthorized(AppError):
    def __init__(self, message="Please log in first"):
        super().__init__(message, status=401)


class Forbidden(AppError):
    def __init__(self, message="You don't have access to that"):
        super().__init__(message, status=403)
