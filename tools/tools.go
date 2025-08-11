package tools

import (
	"bytes"
	"encoding/json"
	"io"
	"net/http"

	"github.com/gin-gonic/gin"
)

func handleSearch(c *gin.Context) {
	query := c.PostForm("query")
	products, err := searchShopCatalog(query)
	msg := ""
	if err != nil {
		msg = "Error searching catalog: " + err.Error()
	}
	renderPageWithHistory(c, query, products, msg, nil, "")
}

func handleAddToCart(c *gin.Context) {
	variantId := c.PostForm("variantId")
	quantity := c.PostForm("quantity")
	arguments := map[string]interface{}{
		"addItems": []map[string]interface{}{
			{
				"variantId": variantId,
				"quantity":  quantity,
			},
		},
	}
	payload := map[string]interface{}{
		"jsonrpc": "2.0",
		"method":  "tools/call",
		"id":      1,
		"params": map[string]interface{}{
			"name":      "update_cart",
			"arguments": arguments,
		},
	}
	payloadBytes, _ := json.Marshal(payload)
	resp, err := http.Post(mcpURL, "application/json", bytes.NewBuffer(payloadBytes))
	msg := "Added to cart!"
	if err != nil {
		msg = "Error adding to cart: " + err.Error()
	} else {
		defer resp.Body.Close()
		if resp.StatusCode != 200 {
			body, _ := io.ReadAll(resp.Body)
			msg = "Error adding to cart: " + string(body)
		}
	}
	renderPageWithHistory(c, "", nil, msg, nil, "")
}

func searchShopCatalog(query string) ([]Product, error) {
	payload := map[string]interface{}{
		"jsonrpc": "2.0",
		"method":  "tools/call",
		"id":      1,
		"params": map[string]interface{}{
			"name": "search_shop_catalog",
			"arguments": map[string]interface{}{
				"query":   query,
				"context": map[string]interface{}{"shop": "newbie-test-store.myshopify.com"},
			},
		},
	}
	payloadBytes, _ := json.Marshal(payload)
	resp, err := http.Post(mcpURL, "application/json", bytes.NewBuffer(payloadBytes))
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	body, _ := io.ReadAll(resp.Body)
	var result map[string]interface{}
	if err := json.Unmarshal(body, &result); err != nil {
		return nil, err
	}
	products := []Product{}
	if result != nil {
		if res, ok := result["result"].(map[string]interface{}); ok {
			if content, ok := res["content"].([]interface{}); ok && len(content) > 0 {
				if first, ok := content[0].(map[string]interface{}); ok {
					if text, ok := first["text"].(string); ok {
						var parsed struct {
							Products []Product `json:"products"`
						}
						if err := json.Unmarshal([]byte(text), &parsed); err == nil {
							products = parsed.Products
						}
					}
				}
			}
		}
	}
	return products, nil
}
