using wt_lab8_8razor_postgresql_ostashevskaya.Data;
using wt_lab8_8razor_postgresql_ostashevskaya.Models;
using Microsoft.AspNetCore.Mvc.RazorPages;
using Microsoft.EntityFrameworkCore;

namespace wt_lab8_8razor_postgresql_ostashevskaya.Pages;

public class IndexModel : PageModel
{
    private readonly AppDbContext _context;

    public IndexModel(AppDbContext context)
    {
        _context = context;
    }

    public IReadOnlyList<Product> LatestProducts { get; private set; } = Array.Empty<Product>();

    public int ProductCount { get; private set; }

    public int TotalQuantity { get; private set; }

    public decimal TotalValue { get; private set; }

    public int CategoryCount { get; private set; }

    public async Task OnGetAsync()
    {
        var products = await _context.Products
            .AsNoTracking()
            .OrderByDescending(product => product.ReceivedAt)
            .ToListAsync();

        ProductCount = products.Count;
        TotalQuantity = products.Sum(product => product.Quantity);
        TotalValue = products.Sum(product => product.TotalValue);
        CategoryCount = products.Select(product => product.Category).Distinct().Count();
        LatestProducts = products.Take(3).ToList();
    }
}
