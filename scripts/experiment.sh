#!/bin/bash

# ================= CONFIGURATION =================
LINUX_USER=$(whoami)
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
PROJECT_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)

EB_PATH="$PROJECT_ROOT/EnergiBridge/target/release/energibridge"
VENV_PYTHON="$PROJECT_ROOT/venv/bin/python3"
SCROLL_SCRIPT="$SCRIPT_DIR/scroll_bot.py"
DATA_DIR="$PROJECT_ROOT/data"

mkdir -p "$DATA_DIR"

# ================= ARGUMENTS =================
MODE=$1
SITE_NAME=$2
URL=$3

if [ -z "$MODE" ] || [ -z "$SITE_NAME" ] || [ -z "$URL" ]; then
    echo "ERROR: Missing arguments!"
    echo "Usage: ./experiment.sh [clean|adblock] [site_name] [url]"
    exit 1
fi

if [ ! -f "$VENV_PYTHON" ]; then
    echo "ERROR: Virtual environment not found at $VENV_PYTHON"
    exit 1
fi

# ================= FILENAME SETUP =================
# We generate the timestamp INSIDE the script so it is unique for every iteration.
# %s is seconds, %N is nanoseconds to prevent any filename collisions.
TIMESTAMP=$(date +%s_%N)
OUTPUT_FILE="$DATA_DIR/results_${SITE_NAME}_${MODE}_${TIMESTAMP}.csv"

# ================= PROFILE SETUP =================
if [ "$MODE" == "clean" ]; then
    # Create a fresh temporary profile for Clean mode
    PROFILE_DIR=$(mktemp -d)
elif [ "$MODE" == "adblock" ]; then
    # Use the existing persistent profile for Adblock
    PROFILE_DIR="$PROJECT_ROOT/profiles/adblock"
    
    if [ ! -d "$PROFILE_DIR" ]; then
        echo "ERROR: Adblock profile not found at $PROFILE_DIR"
        exit 1
    fi

    # Clear cache but keep the extension settings
    rm -rf "$PROFILE_DIR/Default/Cache"
    rm -rf "$PROFILE_DIR/Default/Code Cache"
    rm -rf "$PROFILE_DIR/Default/GPUCache"
else
    echo "Usage: bash experiment.sh [clean|adblock] [site_name] [url]"
    exit 1
fi

# ================= EXECUTION =================
echo "Starting EnergiBridge Mode: $MODE | Site: $SITE_NAME"
echo "Saving to: $OUTPUT_FILE"

# Use -E to preserve environment variables, but run the bot as the regular user
sudo -E "$EB_PATH" \
    --output "$OUTPUT_FILE" \
    --summary \
    -- \
    sudo -u "$LINUX_USER" "$VENV_PYTHON" "$SCROLL_SCRIPT" "$URL" "$PROFILE_DIR"

# ================= CLEANUP =================
if [ "$MODE" == "clean" ]; then
    # Delete the temporary profile created for this clean run
    rm -rf "$PROFILE_DIR"
fi

echo "Done."