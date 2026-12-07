import { Component, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { FormsModule } from '@angular/forms';

interface Variation {
  id: number;
  size_name: string;
  colour_name: string;
  quantity: number;
  is_low_stock: boolean;
}

interface Product {
  id: number;
  name: string;
  brand_name: string;
  selling_price: string;
  variations: Variation[];
}

interface User {
  username: string;
  role: 'administrator' | 'sales_operator';
}

@Component({
  imports: [FormsModule],
  selector: 'app-root',
  styleUrl: './app.css',
  templateUrl: './app.html',
})
export class App {
  private readonly http = inject(HttpClient);
  protected readonly title = signal('Deqa Shop');
  protected readonly products = signal<Product[]>([]);
  protected readonly user = signal<User | null>(null);
  protected readonly error = signal('');
  protected readonly username = signal('');
  protected readonly password = signal('');

  constructor() {
    this.http.get<User>('/api/auth/me/', { withCredentials: true }).subscribe({
      next: (user) => {
        this.user.set(user);
        this.loadProducts();
      },
      error: () => {},
    });
  }

  protected login(): void {
    this.error.set('');
    this.http.post<User>('/api/auth/login/', {
      username: this.username(),
      password: this.password(),
    }, { withCredentials: true }).subscribe({
      next: (user) => {
        this.user.set(user);
        this.loadProducts();
      },
      error: () => this.error.set('Invalid username or password'),
    });
  }

  protected logout(): void {
    this.http.post('/api/auth/logout/', {}, { withCredentials: true }).subscribe({
      next: () => {
        this.user.set(null);
        this.products.set([]);
      },
    });
  }

  protected loadProducts(): void {
    this.http.get<Product[] | { results: Product[] }>('/api/products/', { withCredentials: true }).subscribe({
      next: (response) => this.products.set(Array.isArray(response) ? response : response.results),
      error: () => this.error.set('Unable to load inventory'),
    });
  }
}
