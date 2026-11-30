"""Development helper that shows how many SQL queries each page runs."""

from django.db import connection


class QueryCountMiddleware:
    """Count the SQL queries of a request and write the number into the page.

    The base template prints the placeholder __SQL_QUERIES__ in its footer
    (only when DEBUG is on); this middleware replaces it with the real count.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        queries = []

        def count(execute, sql, params, many, context):
            queries.append(sql)
            return execute(sql, params, many, context)

        with connection.execute_wrapper(count):
            response = self.get_response(request)
        if not response.streaming and response.get("Content-Type", "").startswith("text/html"):
            response.content = response.content.replace(b"__SQL_QUERIES__", str(len(queries)).encode())
        return response
