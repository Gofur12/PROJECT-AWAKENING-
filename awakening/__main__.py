from .core import AwakeningCore

def main() -> None:
    core = AwakeningCore()
    core.observe("startup", {"message": "PROJECT AWAKENING prototype initialized"})
    result = core.step()
    print("PROJECT AWAKENING — experimental prototype")
    print("No claim of subjective consciousness is made.")
    print(result)

if __name__ == "__main__":
    main()
