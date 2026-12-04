"""Forward MCP stdio messages to Vinge's stateless, JSON-only HTTPS endpoint."""
import http.client
import json
import os
import sys
from urllib.parse import urlsplit


def send(host, port, token, protocol, message):
    headers = {
        'Accept': 'application/json, text/event-stream',
        'Content-Type': 'application/json',
        'Authorization': 'Bearer ' + token,
    }
    if protocol:
        headers['MCP-Protocol-Version'] = protocol
    # A direct TLS connection never forwards the operator bearer to a redirect.
    connection = http.client.HTTPSConnection(host, port, timeout=65)
    try:
        connection.request('POST', '/mcp', json.dumps(message).encode(), headers)
        response = connection.getresponse()
        if response.status == 202 and 'id' not in message:
            return None
        if response.status != 200:
            raise ValueError('Vinge rejected the request')
        reply = json.load(response)
        if (not isinstance(reply, dict) or reply.get('jsonrpc') != '2.0'
                or reply.get('id') != message['id'] or ('result' in reply) == ('error' in reply)):
            raise ValueError('invalid Vinge response')
        return reply
    finally:
        connection.close()


def main():
    token = os.environ.get('VINGE_OPERATOR_TOKEN')
    if not token or len(sys.argv) != 2:
        sys.exit('Set VINGE_OPERATOR_TOKEN and supply the private Vinge HTTPS /mcp endpoint.')
    try:
        endpoint = urlsplit(sys.argv[1])
        if (endpoint.scheme != 'https' or not endpoint.hostname or endpoint.username is not None
                or endpoint.password is not None or endpoint.path != '/mcp' or endpoint.query or endpoint.fragment):
            raise ValueError
        host, port = endpoint.hostname, endpoint.port
    except ValueError:
        sys.exit('Invalid Vinge HTTPS /mcp endpoint.')

    protocol = None
    for line in sys.stdin.buffer:
        try:
            message = json.loads(line)
            if not isinstance(message, dict):
                raise ValueError
        except (ValueError, RecursionError):
            sys.exit('Invalid MCP stdio message.')
        try:
            reply = send(host, port, token, protocol, message)
            if message.get('method') == 'initialize' and reply and 'result' in reply:
                protocol = reply['result']['protocolVersion']
        except (OSError, http.client.HTTPException, KeyError, ValueError, TypeError, RecursionError):
            # Upstream exception details may contain headers or private server content.
            reply = {'jsonrpc': '2.0', 'id': message.get('id'),
                     'error': {'code': -32603, 'message': 'Vinge MCP request failed. Check endpoint, TLS and operator credential.'}}
        if 'id' in message and reply is not None:
            print(json.dumps(reply), flush=True)


if __name__ == '__main__':
    main()
