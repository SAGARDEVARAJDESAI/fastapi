# Purpose: Contains reusable helper functions
import bcrypt

#it is a utility function that hashes a password using bcrypt and returns the hashed password as a string. The verify function checks if a plain password matches a hashed password by comparing them using bcrypt's checkpw method.
def hash(password: str) -> str:
    password_bytes = password.encode("utf-8")#utf-8 encoding is used to convert the password string into bytes, which is required by the bcrypt library for hashing.

    hashed_password = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed_password.decode("utf-8")


def verify(plain_password: str, hashed_password: str) -> bool:
    return verify_password(plain_password, hashed_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # A malformed or legacy plaintext value in the database is an invalid
    # credential, not an application error. bcrypt.checkpw raises ValueError
    # for hashes that do not have a valid bcrypt salt/format.
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


# hash() converts a plain password into a password hash before saving it.
# verify() checks whether a login password matches the stored hash
