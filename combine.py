
import sys
import pathlib

argv = sys.argv.copy()
argc = len(argv)

VERSION_MAJOR = 0
VERSION_MINOR = 4
VERSION_PATCH = 13

if (argc == 1):
    print(f"\'python3 {argv[0]} --help\' for help page")
    sys.exit()

if (argv[1] == "--help" or argv[1] == "-h"):

    print(f" Description: Combines separate image files into a single image file")
    print(f" \'python3 {argv[0]} --version\' for application version")
    print(f" \'python3 {argv[0]} --error-codes\' for application error_codes")
    print(f" Usage: {sys.argv[0]} [Options] [input-file-paths]")
    print(f" Options:")
    print(f"   -o [file-path]       - output image to [file-path]")
    print(f"   --align-left-right   - align the images from left to right")
    print(f"   --align-top-bottom   - align the images from top to bottom")
    print(f"   --script             - disables interactivity, strict input")
    print(f"   --verbose            - verbose output")
    print(f" ")
    print(f" Dependencies:")
    print(f"   - pygame module (2.x.x)")
    sys.exit()

if (argv[1] == "--version"):
    print(f"Version: {VERSION_MAJOR}.{VERSION_MINOR}.{VERSION_PATCH}")
    sys.exit()

app_error_code_arg_error = 1
app_error_code_filepath_io_error = 2
app_error_code_missing_required_option = 3
app_error_code_colliding_options = 4
app_error_code_image_size_zero = 5
if (argv[1] == "--error-codes"):
    print(f" arg error: {app_error_code_arg_error}")
    print(f" file path input, output error: {app_error_code_filepath_io_error}")
    print(f" missing required option(s): {app_error_code_missing_required_option}")
    print(f" colliding defined options: {app_error_code_colliding_options}")
    print(f" width or height of image is zero: {app_error_code_image_size_zero}")
    sys.exit()

import pygame
pygame.init()

app_option_state_align_left_right = False
app_option_state_align_top_bottom = False
app_option_state_script = False
app_option_state_verbose = False

input_images = []
output_image_filepath = ""
input_images_filepath = []

arg_error_count = 0
skip_arg_count = 0
for arg_index in range(1, argc):

    if (skip_arg_count > 0):
        skip_arg_count -= 1
        continue
    
    arg = argv[arg_index]
    if (arg == "-o"):
        if (arg_index +1 < argc):
            if (output_image_filepath == ""):
                output_image_filepath = argv[arg_index+1]
                skip_arg_count = 1
            else:
                print(f"[ARG] \'-o\', input image can only be assigned once, already {output_image_filepath}", file=sys.stderr)
                arg_error_count += 1
    elif (arg == "--align-left-right"):
        app_option_state_align_left_right = True
    elif (arg == "--align-top-bottom"):
        app_option_state_align_top_bottom = True
    elif (arg == "--script"):
        app_option_state_script = True
    elif (arg == "--verbose"):
        app_option_state_verbose = True
    elif (arg[0] != "-"):
        input_images_filepath.append(arg)
    else:
        print(f"[{argv[0]}] [ARG] \'{arg}\' not recognised", file=sys.stderr)
        arg_error_count += 1
        
if (output_image_filepath == "" and not app_option_state_script):
    print(f"[{argv[0]}] Warning. No output file path specified. using out.png", file=sys.stderr)
    output_image_filepath = "out.png"

if (arg_error_count > 0):
    print(f"[{argv[0]}] Exiting. [ARG] Error count: {arg_error_count}")
    sys.exit(app_error_code_arg_error)

if (app_option_state_align_left_right == False and app_option_state_align_top_bottom == False):
    if (app_option_state_script):
        print(f"[{argv[0]}] Exiting. Need alignment option")
        sys.exit(app_error_code_missing_required_option)
    else:
        print(f"[{argv[0]}] Warning. No alignment option given. Using align left to right", file=sys.stderr)
        app_option_state_align_left_right = True

if (app_option_state_align_left_right and app_option_state_align_top_bottom and app_option_state_script):
    print(f"[{argv[0]}] Exiting. Only one align option can be used at once")
    sys.exit(app_error_code_colliding_options)
elif (app_option_state_align_left_right and app_option_state_align_top_bottom):
    print(f"[{argv[0]}] Warning. Only one align option can be used at once. Using alignment left to right only.", file=sys.stderr)
    app_option_state_align_left_right = True
    app_option_state_align_top_bottom = False

if (input_images_filepath == []):
    print(f"[{argv[0]}] Exiting. Need at least a input image")
    sys.exit(app_error_code_missing_required_option)
if (output_image_filepath == ""):
    print(f"[{argv[0]}] Exiting. Need output image file path")
    sys.exit(app_error_code_missing_required_option)

if (app_option_state_verbose):
    input_images_filepath_str = ""
    for input_image_filepath_index, input_image_filepath in enumerate(input_images_filepath):
        input_images_filepath_str += f"\'{input_image_filepath}\'"
        if (input_image_filepath_index != len(input_images_filepath) -1):
            input_images_filepath_str += ", "
    print(f"[{argv[0]}] [VERBOSE] Input file paths: {input_images_filepath_str}")
    print(f"[{argv[0]}] [VERBOSE] Output file path: {output_image_filepath}")
    print(f"[{argv[0]}] [VERBOSE] Script mode enabled: {app_option_state_script}")
    alignment_type_str = "Unrecognised alignment type"
    if (app_option_state_align_left_right):
        alignment_type_str = "left to right"
    elif (app_option_state_align_top_bottom):
        alignment_type_str = "top to bottom"
    print(f"[{argv[0]}] [VERBOSE] Alignment type: {alignment_type_str}")

# Loading input files from file paths

input_images_surface = []

error_filepath_load_count = 0
for input_filepath_index in input_images_filepath:
    try:
        input_images_surface.append(pygame.image.load(input_filepath_index))
    except FileNotFoundError:
        print(f"[{argv[0]}] Warning. Could not find image \'{input_filepath_index}\'", file=sys.stderr)
        error_filepath_load_count += 1
    except pygame.error:
        print(f"[{argv[0]}] Warning. Could not load image \'{input_filepath_index}\', {sys.exc_info()[1]}", file=sys.stderr)
        error_filepath_load_count += 1

if (error_filepath_load_count > 0 and app_option_state_script):
    print(f"[{argv[0]}] Exiting. Input file path error count: {error_filepath_load_count}")
    sys.exit(app_error_code_filepath_io_error)

max_width = 0
max_height = 0
if (app_option_state_align_left_right):
    for surface in input_images_surface:
        max_width += surface.get_width()
        if (surface.get_height() > max_height):
            max_height = surface.get_height()
    
if (app_option_state_align_top_bottom):
    for surface in input_images_surface:
        max_height += surface.get_height()
        if (surface.get_width() > max_width):
            max_width = surface.get_width()

if (app_option_state_verbose):
    print(f"[{argv[0]}] [VERBOSE] Output image pixel size (width, height): ({max_width}, {max_height})")

if (max_width == 0 or max_height == 0):
    print(f"[{argv[0]}] Exiting. Output image width or height is zero")
    sys.exit(app_error_code_image_size_zero)

output_image_surface = pygame.Surface((max_width, max_height), pygame.SRCALPHA)

offset = [0, 0]
for input_surface in input_images_surface:

    for pixelx in range(input_surface.get_width()):
        for pixely in range(input_surface.get_height()):
            pixel_color = input_surface.get_at((pixelx, pixely))
            output_image_surface.set_at((offset[0]+pixelx, offset[1]+pixely), pixel_color)
    if (app_option_state_align_left_right):
        offset[0] += input_surface.get_width()
    if (app_option_state_align_top_bottom):
        offset[1] += input_surface.get_height()

if (pathlib.Path(output_image_filepath).exists() and not app_option_state_script):
    print(f"Warning. Output image file path: \'{output_image_filepath}\' already exists")
    continue_input = None
    while True:
        continue_input = input("Override file (Y[es] n[o]): ").lower().strip()
        if (continue_input in ["y", "ye", "yes"] or continue_input == ""):
            break
        if (continue_input == "n" or continue_input == "no"):
            print("Exiting program")
            sys.exit()
        print(f"Input option not recognised. Enter y or n")
try:
    pygame.image.save(output_image_surface, output_image_filepath)
except:
    if (app_option_state_script):
        print(f"[{argv[0]}] Exiting. Could not save to file path: {output_image_filepath}")
        sys.exit(app_error_code_filepath_io_error)
    print(f"[{argv[0]}] Could not save to file path: {output_image_filepath}")

    print("Empty input would exit without saving file")
    new_filepath = None
    state_continue = True
    while state_continue:
        new_filepath = input("Enter new file path: ")
        if (new_filepath == ""):
            confirm_input = input("Exit without saving output file (Y[es] n[o]): ")
            confirm_input_lower = confirm_input.lower()
            if (confirm_input_lower in ["y", "ye", "yes"] or confirm_input_lower == ""):
                sys.exit(app_error_code_filepath_io_error)
        try:
            pygame.image.save(output_image_surface, new_filepath)
            state_continue = False
        except:
            print(f"Failed to save to \'{new_filepath}\'")
