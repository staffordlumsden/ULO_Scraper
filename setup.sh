#!/bin/bash

# This script sets up the environment for the ULO Scraper.

# --- Configuration ---
PYTHON_CMD="python3"
VENV_DIR="venv"
REQUIREMENTS_FILE="requirements.txt"

# --- Functions ---
echo_info() {
    echo "[INFO] $1"
}

echo_error() {
    echo "[ERROR] $1" >&2
    exit 1
}

# --- Main Script ---
echo_info "Setting up ULO Scraper environment..."

# 1. Check for Python 3
echo_info "Checking for Python 3..."
if ! command -v $PYTHON_CMD &> /dev/null; then
    echo_error "$PYTHON_CMD is not installed. Please install Python 3 and try again."
fi

echo_info "Python 3 found: $(which $PYTHON_CMD)"

# 2. Create a virtual environment
if [ -d "$VENV_DIR" ]; then
    echo_info "Virtual environment '$VENV_DIR' already exists. Skipping creation."
else
    echo_info "Creating Python virtual environment in '$VENV_DIR'..."
    $PYTHON_CMD -m venv $VENV_DIR || echo_error "Failed to create virtual environment."
fi

# 3. Install dependencies
echo_info "Installing dependencies from $REQUIREMENTS_FILE..."
"$VENV_DIR/bin/pip" install --upgrade pip > /dev/null || echo_error "Failed to upgrade pip."
"$VENV_DIR/bin/pip" install -r "$REQUIREMENTS_FILE" || echo_error "Failed to install dependencies."

# 4. Print success message
echo_info "-------------------------------------------------"
echo_info "Setup complete!"
echo_info "To activate the environment, run:"
echo_info "  source $VENV_DIR/bin/activate"
echo_info "Then, you can run the scraper, for example:"
echo_info "  python -m ulo_scraper crawl https://www.sydney.edu.au/handbooks/law/undergraduate/compulsory-table.html \"a[href*='/units/']\""
echo_info "-------------------------------------------------"
