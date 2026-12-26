"""Small deterministic capacity experiment. Run python -m _memory._tools.benchmark."""
from .._engine.fourier import Field


def main():
    print("dimensions,events,bins,correct_top1")
    for width in (512, 2048):
        field = Field(width)
        for n in range(1, 65):
            field.add(str(n), {f"cue:{n}": 1.0})
            if n in (16, 64):
                for bins in (width, width // 4):
                    hits = sum(field.search({f"cue:{i}": 1.0}, bins)[0][0] == str(i)
                               for i in range(1, n + 1))
                    print(f"{width},{n},{bins},{hits}")


if __name__ == "__main__":
    main()
