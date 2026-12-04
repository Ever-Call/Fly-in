class SyntaxError(Exception):
    def __init__(self, msg: str) -> None:
        super().__init__(msg)

def verify_syntax():
    text = ""
    with open("test.txt", "r") as f:
        print(f)
        for line in f:
            words = line.split()
            if words.count(":") != 1:
                raise SyntaxError("The input text must have only one ':'")
            if words[1] != ":":
                raise SyntaxError("The position of ':' is incorrect")
            if words[0] not in ("start_hub", "end_hub", "hub"):
                raise SyntaxError("Zone type not recognized")
            if "-" in words[2]:
                raise SyntaxError("The name of zone have '-'")
            if not words[3].isdigit():
                raise SyntaxError("The cordinate x not is a integer positive")
            if not words[4].isdigit():
                raise SyntaxError("The cordinate y not is a integer positive")


# em cada linha preciso verificar se existe apenas um ':'
# uma palavra antes de ':'
# um nome qualquer sem '-' apos ':'
# cordenadas x e y (tem que ser inteiros)
# possiveis metadados
