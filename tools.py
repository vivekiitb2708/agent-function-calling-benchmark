"""Deterministic, side-effect-free simulated tools. No external services."""
from datetime import date, timedelta

SCHEMAS = {
    'add': {'a': int, 'b': int},
    'multiply': {'a': int, 'b': int},
    'convert_length': {'meters': int, 'unit': str},
    'inventory_lookup': {'sku': str},
    'shipping_quote': {'quantity': int, 'zone': str},
    'add_days': {'start': str, 'days': int},
}
INVENTORY = {'A100': 12, 'B200': 7, 'C300': 0, 'D400': 25}


def execute(name, args):
    if name not in SCHEMAS:
        raise ValueError('unknown tool')
    schema = SCHEMAS[name]
    if not isinstance(args, dict) or set(args) != set(schema):
        raise ValueError('incorrect argument names')
    for key, typ in schema.items():
        if type(args[key]) is not typ:  # bool is not an integer here
            raise ValueError(f'invalid type: {key}')
    if name == 'add':
        return args['a'] + args['b']
    if name == 'multiply':
        return args['a'] * args['b']
    if name == 'convert_length':
        if args['meters'] < 0 or args['unit'] not in ('cm', 'mm'):
            raise ValueError('invalid length or unit')
        return args['meters'] * {'cm': 100, 'mm': 1000}[args['unit']]
    if name == 'inventory_lookup':
        if args['sku'] not in INVENTORY:
            raise ValueError('unknown SKU')
        return INVENTORY[args['sku']]
    if name == 'shipping_quote':
        if args['quantity'] < 0 or args['zone'] not in ('local', 'remote'):
            raise ValueError('invalid quantity or zone')
        return args['quantity'] * {'local': 4, 'remote': 7}[args['zone']]
    if name == 'add_days':
        try:
            return (date.fromisoformat(args['start']) + timedelta(days=args['days'])).isoformat()
        except (ValueError, OverflowError) as exc:
            raise ValueError('invalid date or offset') from exc


def tool_specs():
    """Provider-neutral function schemas (not a provider API request)."""
    descriptions = {
        'add': 'Add two integers.', 'multiply': 'Multiply two integers.',
        'convert_length': 'Convert nonnegative integer meters to cm or mm.',
        'inventory_lookup': 'Return simulated available units for SKU A100, B200, C300 or D400.',
        'shipping_quote': 'Return simulated USD shipping charge: local $4/unit, remote $7/unit.',
        'add_days': 'Add signed integer days to an ISO date YYYY-MM-DD.'}
    return [{'name': name, 'description': descriptions[name], 'parameters': {
        'type': 'object', 'properties': {k: {'type': 'integer' if t is int else 'string'} for k,t in fields.items()},
        'required': list(fields), 'additionalProperties': False}} for name,fields in SCHEMAS.items()]
