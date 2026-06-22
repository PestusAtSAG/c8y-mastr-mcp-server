#!/bin/bash

NAME="$1"
VERSION="$2"
ISOLATION="$3"
IMG_NAME=$(echo "$NAME" | tr '[:upper:]' '[:lower:]' | tr '[:punct:]' '-')

BUILD_DIR="./build"
DIST_DIR="./dist"
TARGET="$DIST_DIR/$IMG_NAME.zip"

echo "Name: $NAME, Image Name: $IMG_NAME, Version: $VERSION, Isolation: $ISOLATION"
echo "Build directory: $BUILD_DIR"
echo "Dist directory:  $DIST_DIR"
echo "Target location: $TARGET"
echo ""

if ! [[ -d "src" ]]; then
  echo "This script must be run from the project base directory."
  exit 2
fi

# prepare directories
[[ -d "$BUILD_DIR" ]] && rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
[[ -d "$DIST_DIR" ]] && rm -rf "$DIST_DIR"
mkdir -p "$DIST_DIR"

# copy sources
cp requirements.txt "$BUILD_DIR/"
cp -r mastr_mcp "$BUILD_DIR/mastr_mcp"
cp main.py "$BUILD_DIR/"
cp src/Dockerfile "$BUILD_DIR/Dockerfile"

# render cumulocity.json (both substitutions in one pass)
sed -e "s/{VERSION}/$VERSION/g" -e "s/{ISOLATION}/$ISOLATION/g" ./src/cumulocity.json > "$BUILD_DIR/cumulocity.json"

# build Docker image and package
echo "Building Docker image ..."
docker build -t "$IMG_NAME:$VERSION" "$BUILD_DIR"
docker save -o "$DIST_DIR/image.tar" "$IMG_NAME:$VERSION"
zip -j "$TARGET" "$BUILD_DIR/cumulocity.json" "$DIST_DIR/image.tar"

echo ""
echo "Created uploadable archive: $TARGET"
