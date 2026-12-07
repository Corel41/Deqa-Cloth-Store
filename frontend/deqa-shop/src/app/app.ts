import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Component, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Observable, map, of, switchMap } from 'rxjs';

interface Choice { id: number; name: string; }
interface Variation {
  id: number;
  size: number;
  size_name: string;
  colour: number;
  colour_name: string;
  quantity: number;
  low_stock_threshold: number;
  is_low_stock: boolean;
}
interface Product {
  id: number;
  name: string;
  brand: number;
  brand_name: string;
  photograph: string | null;
  buying_price: string;
  selling_price: string;
  variations: Variation[];
}
interface User { username: string; role: 'administrator' | 'sales_operator'; }

@Component({
  imports: [FormsModule],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  private readonly http = inject(HttpClient);
  protected readonly products = signal<Product[]>([]);
  protected readonly brands = signal<Choice[]>([]);
  protected readonly sizes = signal<Choice[]>([]);
  protected readonly colours = signal<Choice[]>([]);
  protected readonly user = signal<User | null>(null);
  protected readonly error = signal('');
  protected readonly notice = signal('');
  protected readonly search = signal('');
  protected readonly busy = signal(false);
  protected readonly username = signal('');
  protected readonly password = signal('');
  protected readonly productName = signal('');
  protected readonly productBrand = signal<number | null>(null);
  protected readonly buyingPrice = signal('');
  protected readonly sellingPrice = signal('');
  protected readonly photograph = signal<File | null>(null);
  protected readonly editingId = signal<number | null>(null);
  protected readonly newBrand = signal('');
  protected readonly variationProductId = signal<number | null>(null);
  protected readonly variationSize = signal('');
  protected readonly variationColour = signal('');
  protected readonly lowStockThreshold = signal(5);
  protected readonly stockVariationId = signal<number | null>(null);
  protected readonly stockQuantity = signal(1);
  protected readonly stockReason = signal('');

  constructor() {
    this.http.get<User>('/api/auth/me/', { withCredentials: true }).subscribe({
      next: (user) => {
        this.user.set(user);
        if (user.role === 'administrator') this.loadInventory();
      },
    });
  }

  protected get isAdmin(): boolean { return this.user()?.role === 'administrator'; }
  protected get visibleProducts(): Product[] {
    const term = this.search().trim().toLowerCase();
    if (!term) return this.products();
    return this.products().filter((product) => [
      product.name, product.brand_name,
      ...product.variations.flatMap((variation) => [variation.size_name, variation.colour_name]),
    ].some((value) => value.toLowerCase().includes(term)));
  }

  protected login(): void {
    this.clearMessages();
    this.busy.set(true);
    this.http.get('/api/auth/csrf/', { withCredentials: true }).pipe(
      switchMap(() => this.http.post<User>('/api/auth/login/', {
        username: this.username(), password: this.password(),
      }, { withCredentials: true, headers: this.csrfHeaders() })),
    ).subscribe({
      next: (user) => {
        this.user.set(user);
        this.password.set('');
        this.busy.set(false);
        if (user.role === 'administrator') this.loadInventory();
      },
      error: () => { this.busy.set(false); this.error.set('Sign-in failed. Check your username and password.'); },
    });
  }

  protected logout(): void {
    this.http.post('/api/auth/logout/', {}, {
      withCredentials: true, headers: this.csrfHeaders(),
    }).subscribe({
      next: () => {
        this.user.set(null);
        this.products.set([]);
        this.clearMessages();
      },
      error: () => this.error.set('Unable to sign out. Please try again.'),
    });
  }

  protected loadInventory(): void {
    this.busy.set(true);
    this.http.get<Product[] | { results: Product[] }>('/api/products/', { withCredentials: true }).subscribe({
      next: (result) => {
        this.products.set(Array.isArray(result) ? result : result.results);
        this.busy.set(false);
      },
      error: () => { this.busy.set(false); this.error.set('Could not load inventory. Please refresh.'); },
    });
    this.http.get<Choice[]>('/api/brands/', { withCredentials: true }).subscribe({ next: (items) => this.brands.set(items) });
    this.http.get<Choice[]>('/api/sizes/', { withCredentials: true }).subscribe({ next: (items) => this.sizes.set(items) });
    this.http.get<Choice[]>('/api/colours/', { withCredentials: true }).subscribe({ next: (items) => this.colours.set(items) });
  }

  protected saveProduct(): void {
    if (!this.productName().trim() || !this.productBrand() || !this.buyingPrice() || !this.sellingPrice()) {
      this.error.set('Enter a product name, brand, buying price, and selling price.');
      return;
    }
    this.clearMessages();
    const body = new FormData();
    body.set('name', this.productName().trim());
    body.set('brand', String(this.productBrand()));
    body.set('buying_price', this.buyingPrice());
    body.set('selling_price', this.sellingPrice());
    if (this.photograph()) body.set('photograph', this.photograph() as File);
    const id = this.editingId();
    const request = id
      ? this.http.patch<Product>(`/api/products/${id}/`, body, { withCredentials: true, headers: this.csrfHeaders() })
      : this.http.post<Product>('/api/products/', body, { withCredentials: true, headers: this.csrfHeaders() });
    this.busy.set(true);
    request.subscribe({
      next: () => {
        this.resetProductForm();
        this.notice.set(id ? 'Product details saved.' : 'Product created. Add its size and colour variations next.');
        this.loadInventory();
      },
      error: (response) => { this.busy.set(false); this.error.set(this.apiError(response, 'Could not save product. Check the details and try again.')); },
    });
  }

  protected editProduct(product: Product): void {
    this.editingId.set(product.id);
    this.productName.set(product.name);
    this.productBrand.set(product.brand);
    this.buyingPrice.set(product.buying_price);
    this.sellingPrice.set(product.selling_price);
    this.photograph.set(null);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  protected resetProductForm(): void {
    this.editingId.set(null);
    this.productName.set('');
    this.productBrand.set(null);
    this.buyingPrice.set('');
    this.sellingPrice.set('');
    this.photograph.set(null);
  }

  protected addBrand(): void {
    const name = this.newBrand().trim();
    if (!name) return;
    this.http.post<Choice>('/api/brands/', { name }, { withCredentials: true, headers: this.csrfHeaders() }).subscribe({
      next: (brand) => { this.brands.set([...this.brands(), brand].sort((a, b) => a.name.localeCompare(b.name))); this.productBrand.set(brand.id); this.newBrand.set(''); this.notice.set('Brand added.'); },
      error: (response) => this.error.set(this.apiError(response, 'Could not add brand. It may already exist.')),
    });
  }

  protected onPhotoSelected(event: Event): void {
    this.photograph.set((event.target as HTMLInputElement).files?.[0] ?? null);
  }

  protected startVariation(productId: number): void {
    this.variationProductId.set(this.variationProductId() === productId ? null : productId);
    this.variationSize.set('');
    this.variationColour.set('');
  }

  protected addVariation(product: Product): void {
    const sizeName = this.variationSize().trim();
    const colourName = this.variationColour().trim();
    if (!sizeName || !colourName) { this.error.set('Enter both a size and a colour.'); return; }
    this.clearMessages();
    this.ensureChoice('sizes', this.sizes(), sizeName).pipe(
      switchMap((size) => this.ensureChoice('colours', this.colours(), colourName).pipe(map((colour) => ({ size, colour })))),
      switchMap(({ size, colour }) => this.http.post<Variation>('/api/variations/', {
        product: product.id, size: size.id, colour: colour.id, low_stock_threshold: this.lowStockThreshold(),
      }, { withCredentials: true, headers: this.csrfHeaders() })),
    ).subscribe({
      next: () => {
        this.variationProductId.set(null);
        this.notice.set(`Variation added to ${product.name}. Add its starting stock below.`);
        this.loadInventory();
      },
      error: (response) => this.error.set(this.apiError(response, 'Could not add variation. This size and colour may already exist for the product.')),
    });
  }

  private ensureChoice(endpoint: 'sizes' | 'colours', choices: Choice[], name: string): Observable<Choice> {
    const existing = choices.find((choice) => choice.name.toLowerCase() === name.toLowerCase());
    if (existing) return of(existing);
    return this.http.post<Choice>(`/api/${endpoint}/`, { name }, { withCredentials: true, headers: this.csrfHeaders() }).pipe(
      map((created) => {
        const update = endpoint === 'sizes' ? this.sizes : this.colours;
        update.set([...update(), created].sort((a, b) => a.name.localeCompare(b.name)));
        return created;
      }),
    );
  }

  protected startStock(variationId: number): void {
    this.stockVariationId.set(this.stockVariationId() === variationId ? null : variationId);
    this.stockQuantity.set(1);
    this.stockReason.set('');
  }

  protected addStock(variation: Variation): void {
    if (!Number.isInteger(this.stockQuantity()) || this.stockQuantity() <= 0) {
      this.error.set('Stock quantity must be a whole number greater than zero.');
      return;
    }
    this.clearMessages();
    this.http.post(`/api/variations/${variation.id}/add_stock/`, {
      quantity: this.stockQuantity(), reason: this.stockReason().trim(),
    }, { withCredentials: true, headers: this.csrfHeaders() }).subscribe({
      next: () => { this.stockVariationId.set(null); this.notice.set('Stock received and recorded in movement history.'); this.loadInventory(); },
      error: (response) => this.error.set(this.apiError(response, 'Could not record stock.')),
    });
  }

  protected money(value: string): string {
    const amount = Number(value);
    return Number.isFinite(amount) ? amount.toLocaleString('en-KE', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : value;
  }

  private csrfHeaders(): HttpHeaders {
    const token = document.cookie.split('; ').find((part) => part.startsWith('csrftoken='))?.split('=').slice(1).join('=');
    return token ? new HttpHeaders({ 'X-CSRFToken': decodeURIComponent(token) }) : new HttpHeaders();
  }

  private apiError(response: { error?: unknown }, fallback: string): string {
    const data = response.error as Record<string, unknown> | null;
    if (!data) return fallback;
    const detail = data['detail'];
    if (typeof detail === 'string') return detail;
    const field = Object.entries(data).find(([, value]) => Array.isArray(value) && typeof value[0] === 'string');
    return field ? `${field[0]}: ${(field[1] as string[])[0]}` : fallback;
  }

  private clearMessages(): void { this.error.set(''); this.notice.set(''); }
}
