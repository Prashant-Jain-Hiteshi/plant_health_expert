class UserAlreadyExistsException(Exception):
    pass

class UserNotFoundException(Exception):
    pass

class InvalidCredentialsException(Exception):
    pass

class UnauthorizedException(Exception):
    pass

class ForbiddenException(Exception):
    pass

# Taxonomy exceptions
class TaxonomyNotFoundException(Exception):
    pass

class TaxonomyValidationException(Exception):
    pass

class TaxonomyHasChildrenException(Exception):
    pass
