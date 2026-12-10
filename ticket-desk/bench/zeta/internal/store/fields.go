package store

import (
	"strings"

	"github.com/aws/aws-sdk-go-v2/feature/dynamodb/attributevalue"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

const AttrLastActor = "last_actor"

func Fields(item any) (map[string]any, error) {
	av, err := attributevalue.MarshalMap(item)
	if err != nil {
		return nil, err
	}
	return FieldsOf(av)
}

func FieldsOf(av map[string]types.AttributeValue) (map[string]any, error) {
	out := map[string]any{}
	if err := attributevalue.UnmarshalMap(av, &out); err != nil {
		return nil, err
	}
	return out, nil
}

func IsKeyField(name string) bool {
	switch name {
	case AttrPK, AttrSK, AttrLastActor, "version", "updated_at":
		return true
	}
	return strings.HasSuffix(name, "_pk") || strings.HasSuffix(name, "_sk")
}
