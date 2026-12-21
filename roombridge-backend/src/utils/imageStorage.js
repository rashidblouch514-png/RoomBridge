const crypto = require("crypto");
const fs = require("fs/promises");
const path = require("path");

const UPLOADS_DIR = path.resolve(__dirname, "../../uploads");
const IMAGE_TYPES = {
  "image/jpeg": ".jpg",
  "image/png": ".png",
  "image/webp": ".webp",
};
const IMAGE_CATEGORIES = new Set(["avatars", "listings", "messages"]);

const storeImage = async (buffer, mimeType, category) => {
  const extension = IMAGE_TYPES[mimeType];
  if (!extension) {
    throw new Error("Unsupported image type.");
  }
  if (!IMAGE_CATEGORIES.has(category)) {
    throw new Error("Unsupported image category.");
  }

  const filename = `${crypto.randomUUID()}${extension}`;
  const publicId = `${category}/${filename}`;
  const directory = path.join(UPLOADS_DIR, category);

  await fs.mkdir(directory, { recursive: true });
  await fs.writeFile(path.join(directory, filename), buffer, { flag: "wx" });

  const baseUrl = (
    process.env.API_URL || `http://localhost:${process.env.PORT || 5000}`
  ).replace(/\/+$/, "");
  const url = `${baseUrl}/uploads/${publicId
    .split("/")
    .map(encodeURIComponent)
    .join("/")}`;

  return { url, public_id: publicId };
};

const removeImage = async (publicId) => {
  if (
    typeof publicId !== "string" ||
    !/^(avatars|listings|messages)\/[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}\.(jpg|png|webp)$/i.test(
      publicId,
    )
  ) {
    return false;
  }

  const filePath = path.resolve(UPLOADS_DIR, publicId);
  if (!filePath.startsWith(`${UPLOADS_DIR}${path.sep}`)) {
    return false;
  }

  try {
    await fs.unlink(filePath);
    return true;
  } catch (error) {
    if (error.code === "ENOENT") return false;
    throw error;
  }
};

module.exports = { UPLOADS_DIR, storeImage, removeImage };
