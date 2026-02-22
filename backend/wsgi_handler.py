"""
WSGI handler for AWS Lambda deployment.
"""

from app import app

def handler(event, context):
    """
    AWS Lambda handler function.
    
    Args:
        event: Lambda event object
        context: Lambda context object
    
    Returns:
        API Gateway response
    """
    # Import serverless-wsgi handler
    try:
        import serverless_wsgi
        return serverless_wsgi.handle_request(app, event, context)
    except ImportError:
        return {
            'statusCode': 500,
            'body': 'serverless-wsgi not installed'
        }
