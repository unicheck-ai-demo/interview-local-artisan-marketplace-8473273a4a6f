from enum import Enum


class OrderStatus(str, Enum):
    PENDING = 'PENDING'
    ACCEPTED = 'ACCEPTED'
    REJECTED = 'REJECTED'
    PROCESSING = 'PROCESSING'
    COMPLETED = 'COMPLETED'
    CANCELED = 'CANCELED'


class DeliveryMethod(str, Enum):
    PICKUP = 'PICKUP'
    LOCAL_DELIVERY = 'LOCAL_DELIVERY'


# Used for easy reference in services and tests
