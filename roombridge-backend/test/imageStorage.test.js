const assert = require("node:assert/strict");
const fs = require("node:fs/promises");
const http = require("node:http");
const path = require("node:path");
const { test } = require("node:test");
const { UPLOADS_DIR, storeImage, removeImage } = require("../src/utils/imageStorage");
const app = require("../src/app");

test("stores and removes a local image without accepting unsafe keys", async () => {
  let image;
  try {
    image = await storeImage(Buffer.from("test image"), "image/png", "listings");

    assert.match(image.public_id, /^listings\/[a-f0-9-]+\.png$/);
    assert.match(image.url, /^http:\/\/localhost:5000\/uploads\/listings\//);
    assert.equal(
      await fs.readFile(path.join(UPLOADS_DIR, image.public_id), "utf8"),
      "test image",
    );
    assert.equal(await removeImage("../package.json"), false);
    assert.equal(await removeImage(image.public_id), true);
    assert.equal(await removeImage(image.public_id), false);
    await assert.rejects(
      storeImage(Buffer.from("test"), "image/svg+xml", "listings"),
      /Unsupported image type/,
    );
  } finally {
    if (image) await removeImage(image.public_id);
  }
});

test("serves stored images from the uploads route", async () => {
  const image = await storeImage(Buffer.from("served image"), "image/png", "avatars");
  const server = http.createServer(app);

  try {
    await new Promise((resolve) => server.listen(0, resolve));
    const { port } = server.address();
    const response = await fetch(
      `http://localhost:${port}/uploads/${image.public_id}`,
    );

    assert.equal(response.status, 200);
    assert.equal(await response.text(), "served image");
  } finally {
    await new Promise((resolve, reject) =>
      server.close((error) => (error ? reject(error) : resolve())),
    );
    await removeImage(image.public_id);
  }
});
