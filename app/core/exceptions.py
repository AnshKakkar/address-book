class AddressNotFoundError(Exception):
    """Raised when an address with a given ID does not exist."""

    def __init__(self, address_id: int):
        self.address_id = address_id
        super().__init__(f"Address with id={address_id} was not found.")
