export class ShopPage {
    constructor(page) {
        this.page = page;
    }

    byId(id) {
        return this.page.getByTestId(id);
    }

    productCard(name) {
        return this.byId('product-card').filter({
            has: this.page.getByText(name, { exact: true }),
        });
    }

    cartItem(name) {
        return this.byId('cart-item').filter({
            has: this.page.getByText(name, { exact: true }),
        });
    }

    async open() {
        await this.page.goto('/');
    }

    async signUp(user) {
        await this.byId('nav-signup').click();
        await this.byId('signup-name').fill(user.name);
        await this.byId('signup-email').fill(user.email);
        await this.byId('signup-password').fill(user.password);
        await this.byId('signup-submit').click();
    }

    async login(user) {
        await this.byId('nav-login').click();
        await this.byId('login-email').fill(user.email);
        await this.byId('login-password').fill(user.password);
        await this.byId('login-submit').click();
    }

    async search(query) {
        await this.byId('product-search').fill(query);
    }

    async addProduct(name) {
        await this.open();
        await this.productCard(name).getByTestId('product-open').click();
        await this.byId('add-to-cart').click();
    }

    async openCart() {
        await this.byId('nav-cart').click();
    }

    async checkout(address) {
        await this.byId('cart-checkout').click();
        await this.byId('checkout-address').fill(address);
        await this.byId('checkout-submit').click();
    }

    async logout() {
        await this.byId('nav-logout').click();
    }
}