""" 
Returns list of guids unique to each contact (aka connection).
I used simple Google Chrome developer tools to extract json payload
from seperate get request.
"""

import json

def get_contacts():
    # Open the file and load its content
    with open('contacts.json', 'r') as file:
        data = json.load(file)

    connections = data['data']['entities']['connections']

    result = []
    for id, _ in connections.items():
        result.append(id)
    return result

if __name__ == '__main__':
    print(get_contacts())

