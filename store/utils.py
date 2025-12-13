STATUS_CHOICE = {
    -1: 'Cancel',
    0: 'Pending Pay',
    1: 'Processing',
    2: 'Shipped',
    3: 'Delivered',
}


def get_tuple_status():
    return [(k, v) for k, v in STATUS_CHOICE.items()]


def display_status(status):
    return STATUS_CHOICE.get(int(status), 'Unknown Status')
