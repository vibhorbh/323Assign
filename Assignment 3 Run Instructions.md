# How to run Assignment 3
To run assignment 3, the Rat26F intermediate code generator, run this in the directory with the assignment3.py Python script:

```bash
python assignment3.py [input file] [output file (optional)]
```

Input file: Path to a file containing Rat26F source code

Output file (optional): The file to store Rat26F intermediate code in. Defaults to 'output.txt' if omitted.

Both the intermediate code and its symbol table are stored in the output file.

For example, to perform intermediate code generation for source code in input.txt and store the results in output.txt, run:

```bash
python assignment3.py input.txt output.txt
```

If an error occurs, the error message will automatically be added to the end of the output file.
