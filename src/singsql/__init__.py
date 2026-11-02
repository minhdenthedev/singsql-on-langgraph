from singsql.cli import parser, process


def main() -> None:
    args = parser.parse_args()
    process(args)

if __name__ == '__main__':
    main()
