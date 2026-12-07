from .s1xx.s101 import S101Parser


PARSERS         = (S101Parser)
PARSER_REGISTRY = { parser.product_type: parser for parser in PARSERS }