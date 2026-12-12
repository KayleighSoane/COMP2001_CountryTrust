import requests
from models import User

auth_url = "https://web.socem.plymouth.ac.uk/COMP2001/auth/api/users"

# when called, function will send authorization request using user's entered credentials. Means this doesn't require credentials to be stored.
def authenticate_user(email, password):
    response = requests.post(
        auth_url,
        json={"email": email, "password": password},
    )

    if response.status_code == 200:
        try:
            json_response = response.json()
            print("Authentication successful:", json_response)
            return User.query.filter_by(Email=email).one_or_none()  # links credentials to existing user by email, returns user object if found, else None
        except requests.JSONDecodeError: # catch JSON decode error if response is not valid JSON
            print("Response is not valid JSON. Response text:\n", response.text)

    else: # if authentication fails, print status code and response text for debugging
        print("Authentication failed with status code:", response.status_code) 
        print("Response text:", response.text)
        return None