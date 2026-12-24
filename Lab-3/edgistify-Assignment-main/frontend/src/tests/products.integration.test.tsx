
import { describe, it, expect, vi } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Products from "../pages/Product";
import { getProducts } from "../api/api";

vi.mock("../api/api", () => ({
  getProducts: vi.fn(),
  addToCart: vi.fn(),
}));

describe("Products integration", () => {
  it("получает товары через API и отображает их на странице", async () => {
    vi.mocked(getProducts).mockResolvedValue({
      data: [
        {
          _id: "product-1",
          title: "Test T-Shirt",
          price: 25,
          images: ["https://example.com/image.jpg"],
          sizes: ["M", "L"],
          brand: "Test Brand",
          discount: "0",
          rating: 5,
          reviews: "10",
        },
      ],
    } as never);

    render(
      <MemoryRouter>
        <Products />
      </MemoryRouter>
    );

    expect(await screen.findByText("Test T-Shirt")).toBeInTheDocument();

    expect(screen.getByText("Test Brand")).toBeInTheDocument();
    expect(screen.getByText("$ 25")).toBeInTheDocument();

    await waitFor(() => {
      expect(getProducts).toHaveBeenCalledTimes(1);
    });
  });
});
